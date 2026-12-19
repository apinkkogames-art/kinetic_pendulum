package com.kineticmusic.pendulum.face

import com.kineticmusic.pendulum.music.*
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.CancellationException

object FaceWav {
    /** 48 kHz PCM16 stereo, mono synth duplicated exactly. Private staging before destination copy. */
    fun write(file: File,mix: FaceMix,commands: List<FaceMusicCommand>,startUs: Long,durationUs: Long,cancelled: ()->Boolean={false}) {
        require(durationUs in 250000..120000000 && startUs>=0)
        val renderer=FaceArrangementRenderer(mix,commands);renderer.skipTo(FaceTime.frame(startUs))
        val frames=FaceTime.frame(durationUs);val bytes=frames*4
        val header=ByteBuffer.allocate(44).order(ByteOrder.LITTLE_ENDIAN)
        header.put("RIFF".toByteArray()).putInt((bytes+36).toInt()).put("WAVEfmt ".toByteArray()).putInt(16)
            .putShort(1).putShort(2).putInt(48000).putInt(192000).putShort(4).putShort(16).put("data".toByteArray()).putInt(bytes.toInt())
        var completed=false
        try {
            file.outputStream().buffered().use { out->
                out.write(header.array());var written=0L
                while(written<frames) {
                    if(cancelled()) throw CancellationException()
                    val count=minOf(1024L,frames-written).toInt();val pcm=FloatArray(count);renderer.render(pcm)
                    val data=ByteBuffer.allocate(count*4).order(ByteOrder.LITTLE_ENDIAN)
                    pcm.forEach { sample->val s=(sample*32767).toInt().toShort();data.putShort(s).putShort(s) }
                    out.write(data.array());written+=count
                }
            }
            require(file.length()==44+bytes);completed=true
        } finally { if(!completed) file.delete() }
    }
}
