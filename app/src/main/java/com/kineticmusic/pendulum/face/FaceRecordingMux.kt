package com.kineticmusic.pendulum.face

import android.content.*
import android.media.*
import android.net.Uri
import android.provider.MediaStore
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.FaceArrangementRenderer
import com.kineticmusic.pendulum.music.FaceTime
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import java.util.concurrent.CancellationException

data class FaceMediaProof(val durationUs: Long,val videoSamples: Int,val audioSamples: Int,val width: Int,val height: Int,
    val firstVideoUs: Long,val lastVideoUs: Long,val firstAudioUs: Long,val lastAudioUs: Long,val pcmSha256: String,val pcmPeak: Float,
    val estimatedClockUncertaintyUs: Long?=null) // Unknown until optical clock-origin validation; not a fabricated bound.
class NoFaceMusicException: IllegalStateException("No audible musical commands in this recording")
/** Video-only CameraX footage + the SAME held-note synth. No mic/capture audio input exists. */
class FaceRecordingMux {
    fun render(video: File,output: File,commands: List<FaceMusicCommand>,recordStartUs: Long,mix: FaceMix,
        cancelled: ()->Boolean={ false },phase: (Int)->Unit={},progress: (Float)->Unit={}): FaceMediaProof {
        fun checkCancel() { if(cancelled()) throw CancellationException("Cancelled") }
        val extractor=MediaExtractor();var codec: MediaCodec?=null;var mux: MediaMuxer?=null
        var started=false;var codecStarted=false;var completed=false
        try {
            extractor.setDataSource(video.path)
            val vi=(0 until extractor.trackCount).single { extractor.getTrackFormat(it).getString(MediaFormat.KEY_MIME)=="video/avc" }
            val vf=extractor.getTrackFormat(vi)
            require(vf.getLong(MediaFormat.KEY_DURATION) in 250_000..121_000_000)
            extractor.selectTrack(vi);val firstV=extractor.sampleTime;require(firstV>=0)
            // CameraX/Media3 may give the final VFR sample an extended duration at stop.
            // End authored audio at the last actual video frame plus measured cadence, rather
            // than synthesizing a long trailing drone from that metadata-only hold.
            val cadence=ArrayList<Long>(64);var prior=firstV;var lastVideo=firstV
            while(extractor.sampleTime>=0) {
                checkCancel();val pts=extractor.sampleTime
                if(pts>prior && cadence.size<64) cadence+=pts-prior
                prior=pts;lastVideo=pts;extractor.advance()
            }
            require(cadence.isNotEmpty()) { "Recording contains fewer than two frames" }
            val frameDuration=cadence.sorted()[cadence.size/2].coerceIn(1,100_000)
            val duration=minOf(vf.getLong(MediaFormat.KEY_DURATION),lastVideo-firstV+frameDuration,120_000_000)
            require(duration>=250_000)
            extractor.seekTo(firstV,MediaExtractor.SEEK_TO_PREVIOUS_SYNC)
            phase(R.string.hand_rendering_audio)
            val renderer=FaceArrangementRenderer(mix,commands)
            renderer.skipTo(FaceTime.frame(recordStartUs))
            val digest=MessageDigest.getInstance("SHA-256");var peak=0f
            val af=MediaFormat.createAudioFormat("audio/mp4a-latm",48000,1).apply {
                setInteger(MediaFormat.KEY_AAC_PROFILE,MediaCodecInfo.CodecProfileLevel.AACObjectLC)
                setInteger(MediaFormat.KEY_BIT_RATE,128000);setInteger(MediaFormat.KEY_MAX_INPUT_SIZE,4096)
            }
            val names=listOf("c2.android.aac.encoder","OMX.google.aac.encoder")
            val encoder=MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos.firstOrNull { it.isEncoder && it.name in names }?.name
                ?: MediaCodecList(MediaCodecList.REGULAR_CODECS).findEncoderForFormat(af) ?: error("AAC unavailable")
            val a=MediaCodec.createByCodecName(encoder).also { codec=it }
            a.configure(af,null,null,MediaCodec.CONFIGURE_FLAG_ENCODE);a.start();codecStarted=true
            val m=MediaMuxer(output.path,MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4).also { mux=it }
            val rotation=if(vf.containsKey(MediaFormat.KEY_ROTATION)) vf.getInteger(MediaFormat.KEY_ROTATION) else 0
            m.setOrientationHint(rotation)
            val vt=m.addTrack(vf);var at=-1;var priming=0L;var packets=0;var frames=0L;var eosQueued=false;var eos=false
            val total=FaceTime.frame(duration);val bi=MediaCodec.BufferInfo()
            var firstA=-1L;var lastA=-1L
            var deadline=System.nanoTime()+30_000_000_000L
            while(!eos) {
                checkCancel();var advanced=false
                if(!eosQueued) {
                    val index=a.dequeueInputBuffer(1000)
                    if(index>=0) {
                        val buffer=checkNotNull(a.getInputBuffer(index)).order(ByteOrder.LITTLE_ENDIAN);buffer.clear()
                        val count=minOf(buffer.remaining()/2,1024,(total-frames).toInt())
                        if(count>0) {
                            val pcm=FloatArray(count);renderer.render(pcm)
                            val bytes=ByteArray(count*2)
                            val shorts=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
                            for(sample in pcm) { peak=maxOf(peak,kotlin.math.abs(sample));shorts.putShort((sample.coerceIn(-1f,1f)*32767).toInt().toShort()) }
                            digest.update(bytes);buffer.put(bytes)
                            a.queueInputBuffer(index,0,bytes.size,FaceTime.us(frames),0);frames+=count
                        } else {
                            a.queueInputBuffer(index,0,0,FaceTime.us(frames),MediaCodec.BUFFER_FLAG_END_OF_STREAM);eosQueued=true
                        }
                        advanced=true
                    }
                }
                while(true) {
                    val index=a.dequeueOutputBuffer(bi,1000)
                    if(index==MediaCodec.INFO_TRY_AGAIN_LATER) break
                    if(index==MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                        val f=a.outputFormat
                        val delay=if(f.containsKey("encoder-delay")) f.getInteger("encoder-delay") else if(encoder in names) 2048 else error("Unknown AAC delay")
                        require(delay in 0..4096 && delay%1024==0);priming=FaceTime.us(delay.toLong())
                        f.removeKey("encoder-delay");f.removeKey("encoder-padding")
                        at=m.addTrack(f);m.start();started=true;advanced=true;continue
                    }
                    if(index<0) continue
                    try {
                        if(bi.size>0 && bi.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG==0) {
                            bi.presentationTimeUs-=priming
                            if(bi.presentationTimeUs>=0 && bi.presentationTimeUs<duration) {
                                require(started && bi.presentationTimeUs>lastA)
                                val buffer=checkNotNull(a.getOutputBuffer(index));buffer.position(bi.offset);buffer.limit(bi.offset+bi.size)
                                m.writeSampleData(at,buffer,bi);if(firstA<0) firstA=bi.presentationTimeUs;lastA=bi.presentationTimeUs;packets++
                            }
                        }
                        if(bi.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM!=0) eos=true
                    } finally { a.releaseOutputBuffer(index,false) }
                    advanced=true
                }
                progress((frames.toFloat()/total)*.8f)
                if(advanced) deadline=System.nanoTime()+30_000_000_000L
                check(System.nanoTime()<deadline) { "AAC stalled" }
            }
            require(started && packets>0)
            if(peak<=.00001f) throw NoFaceMusicException()
            phase(R.string.hand_muxing)
            val data=ByteBuffer.allocateDirect(4*1024*1024);var videoSamples=0;var lastV=-1L
            while(extractor.sampleTime>=0) {
                checkCancel();data.clear();val size=extractor.readSampleData(data,0);if(size<0) break
                val pts=extractor.sampleTime-firstV
                if(pts>=duration) break
                require(pts>lastV)
                val flags=if(extractor.sampleFlags and MediaExtractor.SAMPLE_FLAG_SYNC!=0) MediaCodec.BUFFER_FLAG_KEY_FRAME else 0
                bi.set(0,size,pts,flags);m.writeSampleData(vt,data,bi);videoSamples++;lastV=pts
                extractor.advance()
            }
            require(videoSamples>0 && frames==total && kotlin.math.abs(lastA-lastV)<150_000) {
                "Track endpoint mismatch: duration=$duration lastVideo=$lastV lastAudio=$lastA frames=$videoSamples"
            }
            m.stop();started=false
            val proof=FaceMediaProof(duration,videoSamples,packets,vf.getInteger(MediaFormat.KEY_WIDTH),vf.getInteger(MediaFormat.KEY_HEIGHT),
                0,lastV,firstA,lastA,digest.digest().joinToString("") { "%02x".format(it) },peak)
            phase(R.string.hand_verifying);verify(output);checkCancel()
            completed=true;progress(1f)
            return proof
        } finally {
            extractor.release();if(codecStarted) runCatching { codec?.stop() };runCatching { codec?.release() }
            if(started) runCatching { mux?.stop() };runCatching { mux?.release() }
            if(!completed) output.delete()
        }
    }
    /** Decode video to a real frame and AAC to PCM before any publication. */
    fun verify(file: File) {
        val retriever=MediaMetadataRetriever()
        try {
            retriever.setDataSource(file.path)
            val duration=checkNotNull(retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)).toLong()*1000
            for(time in listOf(0L,duration/2,(duration-100_000).coerceAtLeast(0))) checkNotNull(retriever.getFrameAtTime(time)).recycle()
        } finally { retriever.release() }
        val x=MediaExtractor();var decoder: MediaCodec?=null
        try {
            x.setDataSource(file.path)
            val video=(0 until x.trackCount).count { x.getTrackFormat(it).getString(MediaFormat.KEY_MIME)=="video/avc" }
            val audio=(0 until x.trackCount).single { x.getTrackFormat(it).getString(MediaFormat.KEY_MIME)=="audio/mp4a-latm" }
            require(video==1);x.selectTrack(audio)
            val format=x.getTrackFormat(audio);val d=MediaCodec.createDecoderByType("audio/mp4a-latm").also { decoder=it }
            d.configure(format,null,null,0);d.start();var inputDone=false;var decoded=0L
            val bi=MediaCodec.BufferInfo();val deadline=System.nanoTime()+30_000_000_000L
            while(System.nanoTime()<deadline) {
                if(!inputDone) {
                    val index=d.dequeueInputBuffer(1000)
                    if(index>=0) {
                        val buffer=checkNotNull(d.getInputBuffer(index));val size=x.readSampleData(buffer,0)
                        if(size<0) { d.queueInputBuffer(index,0,0,0,MediaCodec.BUFFER_FLAG_END_OF_STREAM);inputDone=true }
                        else { d.queueInputBuffer(index,0,size,x.sampleTime,0);x.advance() }
                    }
                }
                val index=d.dequeueOutputBuffer(bi,1000)
                if(index>=0) {
                    decoded+=bi.size;val done=bi.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM!=0;d.releaseOutputBuffer(index,false)
                    if(done) { require(decoded>0);return }
                }
            }
            error("AAC decode timeout")
        } finally { runCatching { decoder?.stop() };runCatching { decoder?.release() };x.release() }
    }
}

data class FaceRecording(val uri: Uri,val name: String,val durationMs: Long)
class FaceRecordingStore(private val context: Context) {
    companion object { const val PATH="Movies/Kinetic Music/Face Music/";const val PREFIX="Kinetic_Face_" }
    /** Only newly created session/QA destinations may be passed by callers. */
    fun deleteCreatedUri(uri: Uri): Boolean =
        if(android.provider.DocumentsContract.isDocumentUri(context,uri))
            android.provider.DocumentsContract.deleteDocument(context.contentResolver,uri)
        else context.contentResolver.delete(uri,null,null)>0
    /** Owner-confirmed library action; restrict deletion to a currently listed Hand export. */
    fun deleteSaved(uri: Uri): Boolean {
        if(list().none { it.uri==uri }) return false
        if(!deleteCreatedUri(uri)) return false
        val preferences=context.getSharedPreferences("face_result_documents",Context.MODE_PRIVATE)
        val old=runCatching { org.json.JSONArray(preferences.getString("results","[]")) }.getOrDefault(org.json.JSONArray())
        val kept=org.json.JSONArray()
        for(i in 0 until old.length()) if(old.optJSONObject(i)?.optString("uri")!=uri.toString()) kept.put(old.get(i))
        preferences.edit().putString("results",kept.toString()).apply()
        return true
    }
    fun displayName(uri: Uri): String=runCatching {
        context.contentResolver.query(uri,arrayOf(android.provider.OpenableColumns.DISPLAY_NAME),null,null,null)?.use {
            if(it.moveToFirst()) it.getString(0) else null
        }
    }.getOrNull() ?: PREFIX+"recording.mp4"
    fun copyVerified(file: File,target: Uri,cancelled: ()->Boolean) {
        try {
            checkNotNull(context.contentResolver.openOutputStream(target,"wt")).use { out ->
                file.inputStream().use { input ->
                    val bytes=ByteArray(64*1024)
                    while(true) {
                        if(cancelled()) throw CancellationException()
                        val count=input.read(bytes);if(count<0) break;out.write(bytes,0,count)
                    }
                }
            }
            val digest=MessageDigest.getInstance("SHA-256")
            fun hash(input: java.io.InputStream): ByteArray=input.use { stream->
                digest.reset();val buffer=ByteArray(65536)
                while(true) { if(cancelled()) throw CancellationException();val n=stream.read(buffer);if(n<0) break;digest.update(buffer,0,n) }
                digest.digest()
            }
            val expected=hash(file.inputStream())
            val actual=hash(checkNotNull(context.contentResolver.openInputStream(target)))
            require(expected.contentEquals(actual)) { "Destination content verification failed" }
        } catch(error: Exception) { runCatching { deleteCreatedUri(target) };throw error }
    }
    fun rememberDocument(uri: Uri,durationMs: Long) {
        // Only user-selected result URIs; no broad media permission or camera/landmark data.
        try { context.contentResolver.takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION) }
        catch(_: SecurityException) { return } // Some document providers grant access for this session only.
        val preferences=context.getSharedPreferences("face_result_documents",Context.MODE_PRIVATE)
        val old=runCatching { org.json.JSONArray(preferences.getString("results","[]")) }.getOrDefault(org.json.JSONArray())
        val rows=org.json.JSONArray().put(org.json.JSONObject().put("uri",uri.toString()).put("duration",durationMs))
        for(i in 0 until minOf(old.length(),99)) if(old.getJSONObject(i).getString("uri")!=uri.toString()) rows.put(old.getJSONObject(i))
        preferences.edit().putString("results",rows.toString()).apply()
    }
    fun publish(file: File,cancelled: ()->Boolean): Uri {
        val resolver=context.contentResolver
        val values=ContentValues().apply {
            put(MediaStore.Video.Media.DISPLAY_NAME,PREFIX+System.currentTimeMillis()+".mp4");put(MediaStore.Video.Media.MIME_TYPE,"video/mp4")
            put(MediaStore.Video.Media.RELATIVE_PATH,PATH);put(MediaStore.Video.Media.IS_PENDING,1)
        }
        val uri=checkNotNull(resolver.insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI,values))
        try {
            copyVerified(file,uri,cancelled)
            if(cancelled()) throw CancellationException()
            check(resolver.update(uri,ContentValues().apply { put(MediaStore.Video.Media.IS_PENDING,0) },null,null)==1)
            return uri
        } catch(e: Throwable) { resolver.delete(uri,null,null);throw e }
    }
    fun list(): List<FaceRecording> {
        val out=ArrayList<FaceRecording>();val columns=arrayOf(MediaStore.Video.Media._ID,MediaStore.Video.Media.DISPLAY_NAME,MediaStore.Video.Media.DURATION)
        context.contentResolver.query(MediaStore.Video.Media.EXTERNAL_CONTENT_URI,columns,
            "${MediaStore.Video.Media.RELATIVE_PATH}=? AND ${MediaStore.Video.Media.IS_PENDING}=0 AND ${MediaStore.Video.Media.OWNER_PACKAGE_NAME}=?",
            arrayOf(PATH,context.packageName),"${MediaStore.Video.Media.DATE_ADDED} DESC")?.use { c ->
            while(c.moveToNext()) if(c.getString(1).startsWith(PREFIX))
                out+=FaceRecording(ContentUris.withAppendedId(MediaStore.Video.Media.EXTERNAL_CONTENT_URI,c.getLong(0)),c.getString(1),c.getLong(2))
        }
        val preferences=context.getSharedPreferences("face_result_documents",Context.MODE_PRIVATE)
        val rows=runCatching { org.json.JSONArray(preferences.getString("results","[]")) }.getOrDefault(org.json.JSONArray())
        for(i in 0 until rows.length()) {
            val row=rows.getJSONObject(i);val uri=Uri.parse(row.getString("uri"))
            val name=runCatching { context.contentResolver.query(uri,arrayOf(android.provider.OpenableColumns.DISPLAY_NAME),null,null,null)?.use {
                if(it.moveToFirst()) it.getString(0) else null
            } }.getOrNull() ?: continue
            out+=FaceRecording(uri,name,row.getLong("duration"))
        }
        return out
    }
}
