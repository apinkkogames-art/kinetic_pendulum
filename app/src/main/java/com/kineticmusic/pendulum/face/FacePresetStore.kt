package com.kineticmusic.pendulum.face

import android.content.Context
import androidx.datastore.preferences.core.*
import com.kineticmusic.pendulum.data.preferences
import com.kineticmusic.pendulum.music.Timbre
import kotlinx.coroutines.flow.first
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

data class FaceCustomPreset(val id: String,val mix: FaceMix)
object FaceMixCodec {
    fun encode(m: FaceMix)=JSONObject().put("schema",m.schema).put("revision",m.revision).put("factoryId",m.factoryId)
        .put("name",m.name).put("bpm",m.bpm).put("transpose",m.transpose).put("register",m.register).put("volume",m.volume)
        .put("programs",JSONArray(m.programs.map { it.name })).put("gains",JSONArray(m.gains)).put("muted",JSONArray(m.muted))
        .put("maxEnergy",m.maxEnergy).put("sensitivity",m.sensitivity).put("gestures",m.gestures).put("variation",m.variation)
    fun decode(j: JSONObject): FaceMix {
        val programs=j.getJSONArray("programs");val gains=j.getJSONArray("gains");val muted=j.getJSONArray("muted")
        require(programs.length()==3 && gains.length()==3 && muted.length()==3)
        return FaceMix(j.getString("factoryId"),j.getString("name"),j.getInt("bpm"),j.getInt("transpose"),j.getInt("register"),j.getInt("volume"),
            (0..2).map { Timbre.valueOf(programs.getString(it)) },(0..2).map { gains.getInt(it) },(0..2).map { muted.getBoolean(it) },
            j.getInt("maxEnergy"),j.getInt("sensitivity"),j.getInt("gestures"),j.getInt("variation"),j.getInt("schema"),j.getInt("revision")).frozen()
    }
}
/** Separate bounded DataStore field; no composition migrations, no biometric state. */
class FacePresetStore(private val context: Context) {
    private val key=stringPreferencesKey("face_custom_presets_v1")
    private fun decode(raw: String?): List<FaceCustomPreset> {
        if(raw==null) return emptyList()
        require(raw.length<=256_000)
        val a=JSONArray(raw);require(a.length()<=100)
        val rows=(0 until a.length()).map { i->val j=a.getJSONObject(i)
            FaceCustomPreset(j.getString("id").also { require(it.matches(Regex("face_[a-f0-9-]{36}"))) },FaceMixCodec.decode(j.getJSONObject("mix"))) }
        require(rows.map { it.id }.distinct().size==rows.size);return rows
    }
    suspend fun list()=decode(context.preferences.data.first()[key])
    suspend fun save(mix: FaceMix,id: String?=null): FaceCustomPreset {
        val row=FaceCustomPreset(id ?: "face_${UUID.randomUUID()}",mix.frozen());require(mix.name.isNotBlank())
        context.preferences.edit { prefs->
            val before=decode(prefs[key]);require(id==null || before.any { it.id==id })
            val next=listOf(row)+before.filter { it.id!=row.id };require(next.size<=100)
            prefs[key]=JSONArray(next.map { JSONObject().put("id",it.id).put("mix",FaceMixCodec.encode(it.mix)) }).toString().also { require(it.length<=256_000) }
        }
        return row
    }
    suspend fun delete(id: String) {
        context.preferences.edit { prefs->val before=decode(prefs[key]);require(before.any { it.id==id })
            prefs[key]=JSONArray(before.filter { it.id!=id }.map { JSONObject().put("id",it.id).put("mix",FaceMixCodec.encode(it.mix)) }).toString()
        }
    }
}
