package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.os.Bundle
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest

/** Read-only logical snapshot. No owner titles, raw identifiers, notes or media leave the device. */
class RevisionDataSnapshot: Instrumentation() {
    private var label="before"
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);label=arguments?.getString("label") ?: label;start() }
    override fun onStart() {
        val out=JSONObject();val bundle=Bundle()
        try {
            val app=targetContext.applicationContext as PendulumApplication
            fun digest(s: String)=MessageDigest.getInstance("SHA-256").digest(s.toByteArray()).joinToString("") { "%02x".format(it) }
            val rows=runBlocking { app.repository.creations.first() }
            out.put("creations",JSONArray(rows.map { JSONObject().put("identity",digest(it.id)).put("composition",digest(it.compositionJson)) }))
                .put("count",rows.size).put("favorites",digest(runBlocking { app.preferences.songFavorites.first() }.sorted().joinToString("|")))
                .put("result","PASS_READ_ONLY")
            File(targetContext.getExternalFilesDir(null),"phase08br1/data_$label.json").apply { parentFile!!.mkdirs() }.writeText(out.toString(2))
        } catch(e: Throwable) { out.put("result","FAIL").put("error",e.javaClass.simpleName) }
        bundle.putString("snapshot",out.toString());finish(android.app.Activity.RESULT_OK,bundle)
    }
}
