package com.kineticmusic.pendulum.video

import android.media.*
import com.kineticmusic.pendulum.gl.KineticGlScene
import com.kineticmusic.pendulum.music.*
import java.io.FileDescriptor
import java.nio.ByteBuffer

data class Mp4Progress(val videoFrames: Int = 0, val audioFrames: Long = 0, val finalizing: Boolean = false)
data class Mp4Encoding(val videoEncoder: String, val audioEncoder: String, val bitrate: Int,
    val bitrateMode: Int, val videoSamples: Int, val audioPackets: Int, val skippedPrimingPackets: Int,
    val pcm: PcmRenderResult, val primingFrames: Int)

/** Bounded, single-worker EGL -> AVC and original PCM -> AAC. No playback/capture APIs. */
class NativeMp4Renderer {
    data class Capabilities(val video: String, val audio: String, val bitrate: Int, val mode: Int)
    companion object {
        // String keys also permit querying optional codec metadata on API29.
        private const val ENCODER_DELAY="encoder-delay"
        private const val ENCODER_PADDING="encoder-padding"
        private fun videoFormat(rate: Int, mode: Int) = MediaFormat.createVideoFormat("video/avc",720,1280).apply {
            setInteger(MediaFormat.KEY_COLOR_FORMAT,MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface)
            setInteger(MediaFormat.KEY_BIT_RATE,rate); setInteger(MediaFormat.KEY_FRAME_RATE,30)
            setInteger(MediaFormat.KEY_I_FRAME_INTERVAL,1); setInteger(MediaFormat.KEY_BITRATE_MODE,mode)
            setInteger(MediaFormat.KEY_PROFILE,MediaCodecInfo.CodecProfileLevel.AVCProfileBaseline)
            setInteger(MediaFormat.KEY_MAX_B_FRAMES,0)
        }
        private fun audioFormat() = MediaFormat.createAudioFormat("audio/mp4a-latm",48000,2).apply {
            setInteger(MediaFormat.KEY_AAC_PROFILE,MediaCodecInfo.CodecProfileLevel.AACObjectLC)
            setInteger(MediaFormat.KEY_BIT_RATE,VideoTimeline.AUDIO_BITRATE)
            setInteger(MediaFormat.KEY_MAX_INPUT_SIZE,16384)
        }
        fun capabilities(): Capabilities {
            val list=MediaCodecList(MediaCodecList.REGULAR_CODECS)
            for(info in list.codecInfos.filter { it.isEncoder && it.supportedTypes.any { t -> t.equals("video/avc",true) } }) {
                val caps=info.getCapabilitiesForType("video/avc")
                if(!caps.colorFormats.contains(MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface)) continue
                val video=caps.videoCapabilities ?: continue
                if(!video.areSizeAndRateSupported(720,1280,30.0)) continue
                val rate=VideoTimeline.BITRATE.coerceIn(video.bitrateRange.lower,video.bitrateRange.upper)
                val mode=if(caps.encoderCapabilities.isBitrateModeSupported(MediaCodecInfo.EncoderCapabilities.BITRATE_MODE_VBR))
                    MediaCodecInfo.EncoderCapabilities.BITRATE_MODE_VBR else MediaCodecInfo.EncoderCapabilities.BITRATE_MODE_CBR
                if(!caps.encoderCapabilities.isBitrateModeSupported(mode) || !caps.isFormatSupported(videoFormat(rate,mode))) continue
                // Prefer the platform AOSP implementation whose 2048-sample AAC-LC
                // priming has been measured with decoded PCM. Vendor codecs must
                // report encoder-delay explicitly before they can be used safely.
                val audio=list.codecInfos.firstOrNull { codec -> codec.isEncoder &&
                    codec.name in listOf("c2.android.aac.encoder","OMX.google.aac.encoder") &&
                    codec.getCapabilitiesForType("audio/mp4a-latm").isFormatSupported(audioFormat()) }?.name
                    ?: list.findEncoderForFormat(audioFormat()) ?: continue
                return Capabilities(info.name,audio,rate,mode)
            }
            error("No supported 720x1280 AVC Surface + 48kHz stereo AAC-LC encoder")
        }
    }

    fun render(fd: FileDescriptor, composition: Composition, seconds: Int,
        cancellation: RenderCancellation, progress: (Mp4Progress)->Unit = {}): Mp4Encoding {
        // 3 seconds is only for instrumentation development; controller allows product durations only.
        require(seconds == 3 || seconds in WavFormat.durations)
        val c=composition.copy(); val phase=PhaseSnapshot(c); val caps=capabilities()
        var video: MediaCodec?=null; var audio: MediaCodec?=null; var muxer: MediaMuxer?=null
        var surface: android.view.Surface?=null
        val egl=EncoderEglSurface(); val scene=KineticGlScene()
        val signature=GlExportSignature()
        var videoStarted=false; var audioStarted=false; var muxStarted=false; var completed=false
        try {
            cancellation.check()
            val v=MediaCodec.createByCodecName(caps.video).also { video=it }
            v.configure(videoFormat(caps.bitrate,caps.mode),null,null,MediaCodec.CONFIGURE_FLAG_ENCODE)
            surface=v.createInputSurface(); egl.create(checkNotNull(surface)); scene.create(); scene.resize(720,1280)
            signature.create(720,1280)
            v.start(); videoStarted=true
            val a=MediaCodec.createByCodecName(caps.audio).also { audio=it }
            a.configure(audioFormat(),null,null,MediaCodec.CONFIGURE_FLAG_ENCODE); a.start(); audioStarted=true
            val m=MediaMuxer(fd,MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4).also { muxer=it }
            var vt=-1; var at=-1; var videoEos=false; var audioEos=false
            var videoSamples=0; var audioPackets=0; var priming=0
            var primingFrames=0; var primingUs=0L
            var lastV=-1L; var lastA=-1L
            data class Packet(val track: Int, val bytes: ByteArray, val pts: Long, val flags: Int)
            val pending=ArrayDeque<Packet>(); var pendingBytes=0
            fun write(track: Int, buffer: ByteBuffer, meta: MediaCodec.BufferInfo) {
                if(track==vt) { check(meta.presentationTimeUs > lastV); lastV=meta.presentationTimeUs; videoSamples++ }
                else { check(meta.presentationTimeUs > lastA); lastA=meta.presentationTimeUs; audioPackets++ }
                m.writeSampleData(track,buffer,meta)
            }
            fun startMux() {
                if(!muxStarted && vt>=0 && at>=0) {
                    m.start(); muxStarted=true
                    while(pending.isNotEmpty()) {
                        val p=pending.removeFirst(); val bi=MediaCodec.BufferInfo()
                        bi.set(0,p.bytes.size,p.pts,p.flags); write(p.track,ByteBuffer.wrap(p.bytes),bi)
                    }
                    pendingBytes=0
                }
            }
            fun drain(codec: MediaCodec, isVideo: Boolean): Boolean {
                var advanced=false; val bi=MediaCodec.BufferInfo()
                while(true) {
                    cancellation.check()
                    val index=codec.dequeueOutputBuffer(bi,0)
                    if(index==MediaCodec.INFO_TRY_AGAIN_LATER) break
                    if(index==MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                        if(isVideo) { check(vt<0); vt=m.addTrack(codec.outputFormat) }
                        else {
                            check(at<0)
                            val format=codec.outputFormat
                            primingFrames=if(format.containsKey(ENCODER_DELAY)) format.getInteger(ENCODER_DELAY)
                                else if(caps.audio in listOf("c2.android.aac.encoder","OMX.google.aac.encoder")) 2048
                                else error("AAC encoder does not report a verified priming delay")
                            check(primingFrames in 0..4096 && primingFrames%1024==0) { "Unsupported fractional AAC priming" }
                            primingUs=VideoTimeline.sampleMicros(primingFrames.toLong())
                            // Priming packets are trimmed explicitly; do not ask a player to trim twice.
                            format.removeKey(ENCODER_DELAY)
                            format.removeKey(ENCODER_PADDING)
                            at=m.addTrack(format)
                        }
                        startMux(); advanced=true; continue
                    }
                    if(index<0) continue
                    try {
                        if(bi.size>0 && bi.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG==0) {
                            if(!isVideo) bi.presentationTimeUs-=primingUs
                            if(bi.presentationTimeUs<0 && !isVideo) priming++
                            else {
                                check(bi.presentationTimeUs>=0)
                                val buffer=checkNotNull(codec.getOutputBuffer(index))
                                buffer.position(bi.offset); buffer.limit(bi.offset+bi.size)
                                val track=if(isVideo) vt else at; check(track>=0)
                                if(muxStarted) write(track,buffer,bi)
                                else {
                                    val bytes=ByteArray(bi.size); buffer.get(bytes); pendingBytes+=bytes.size
                                    check(pendingBytes<=4*1024*1024) { "Codec format startup exceeded bounded staging" }
                                    pending.addLast(Packet(track,bytes,bi.presentationTimeUs,bi.flags))
                                }
                            }
                        }
                        if(bi.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM!=0) {
                            if(isVideo) videoEos=true else audioEos=true
                        }
                    } finally { codec.releaseOutputBuffer(index,false) }
                    advanced=true
                }
                return advanced
            }
            fun drainBoth(): Boolean { val x=drain(v,true); return drain(a,false) || x }
            var nextFrame=0; var audioFrames=0L
            val totalFrames=seconds*30
            fun frame() {
                cancellation.check(); drainBoth()
                val nanos=VideoTimeline.frameNanos(nextFrame.toLong())
                scene.render(c,nanos,phase::phase,phase::angle,phase::events)
                signature.draw()
                egl.swap(nanos); nextFrame++; drainBoth()
            }
            frame() // first visual at t=0; allows AVC output format discovery.
            fun inputIndex(): Int {
                val deadline=System.nanoTime()+30_000_000_000L
                while(true) {
                    cancellation.check(); drainBoth()
                    val index=a.dequeueInputBuffer(10_000)
                    if(index>=0) return index
                    check(System.nanoTime()<deadline) { "AAC input stalled" }
                }
            }
            val pcm=OfflinePcmRenderer().renderFrames(c,seconds*48000L,cancellation,sink={ bytes,count ->
                var offset=0
                while(offset<count) {
                    val index=inputIndex(); val buffer=checkNotNull(a.getInputBuffer(index)); buffer.clear()
                    val length=minOf(count-offset,buffer.remaining()/4*4); check(length>0)
                    buffer.put(bytes,offset,length)
                    a.queueInputBuffer(index,0,length,VideoTimeline.sampleMicros(audioFrames),0)
                    audioFrames+=length/4; offset+=length; drainBoth()
                    while(nextFrame<totalFrames && nextFrame*1600L<=audioFrames) frame()
                }
                progress(Mp4Progress(nextFrame,audioFrames))
            })
            while(nextFrame<totalFrames) frame()
            val eosIndex=inputIndex()
            a.queueInputBuffer(eosIndex,0,0,VideoTimeline.sampleMicros(audioFrames),MediaCodec.BUFFER_FLAG_END_OF_STREAM)
            v.signalEndOfInputStream()
            progress(Mp4Progress(nextFrame,audioFrames,true))
            var deadline=System.nanoTime()+30_000_000_000L
            while(!videoEos || !audioEos) {
                cancellation.check()
                if(drainBoth()) deadline=System.nanoTime()+30_000_000_000L else Thread.sleep(2)
                check(System.nanoTime()<deadline) { "Encoder EOS stalled" }
            }
            check(muxStarted && videoSamples==totalFrames && audioPackets>0 && pending.isEmpty())
            cancellation.check(); m.stop(); muxStarted=false; completed=true
            return Mp4Encoding(caps.video,caps.audio,caps.bitrate,caps.mode,videoSamples,audioPackets,priming,pcm,primingFrames)
        } finally {
            // Every partially initialized resource is independently released on this worker.
            runCatching { signature.release() };runCatching { scene.release() }; runCatching { egl.close() }; runCatching { surface?.release() }
            if(videoStarted) runCatching { video?.stop() }; runCatching { video?.release() }
            if(audioStarted) runCatching { audio?.stop() }; runCatching { audio?.release() }
            if(muxStarted && !completed) runCatching { muxer?.stop() }; runCatching { muxer?.release() }
        }
    }
}
