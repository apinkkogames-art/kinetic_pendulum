package com.kineticmusic.pendulum.video

import android.content.Context
import android.net.Uri
import androidx.core.content.FileProvider
import java.io.File
import java.security.MessageDigest

/** Only verified recording copies in this dedicated cache directory can be shared. */
object RecordingShare {
    fun prepare(context: Context, verified: File): Uri {
        check(verified.isFile && verified.length()>0)
        fun hash(file: File): String {
            val digest=MessageDigest.getInstance("SHA-256")
            file.inputStream().use { input ->
                val buffer=ByteArray(64*1024)
                while(true) { val size=input.read(buffer);if(size<0) break;digest.update(buffer,0,size) }
            }
            return digest.digest().joinToString("") { "%02x".format(it) }
        }
        val root=File(context.cacheDir,"recording_share").apply { mkdirs() }.canonicalFile
        val digest=hash(verified)
        val file=File(root,"kinetic_${digest.take(16)}.mp4")
        if(!file.isFile || file.length()!=verified.length() || hash(file)!=digest) {
            val temporary=File.createTempFile("copy_",".tmp",root)
            try {
                verified.inputStream().use { input -> temporary.outputStream().use { input.copyTo(it) } }
                check(temporary.length()==verified.length() && hash(temporary)==digest)
                check(temporary.renameTo(file))
            } finally { temporary.delete() }
        }
        // Exact app-created cache names only; never originals or public gallery files.
        val cutoff=System.currentTimeMillis()-24*60*60_000L
        root.listFiles()?.filter { it!=file && it.isFile && it.name.matches(Regex("kinetic_[a-f0-9]{16}\\.mp4")) && it.lastModified()<cutoff }
            ?.forEach { if(it.canonicalFile.parentFile==root) it.delete() }
        return FileProvider.getUriForFile(context,context.packageName+".recordings",file)
    }
}
