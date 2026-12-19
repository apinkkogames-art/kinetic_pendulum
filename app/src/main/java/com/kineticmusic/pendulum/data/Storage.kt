package com.kineticmusic.pendulum.data

import android.content.Context
import androidx.datastore.preferences.core.*
import androidx.datastore.preferences.preferencesDataStore
import androidx.room.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.visual.AnimationFrameRate
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import org.json.JSONObject
import java.util.UUID

val Context.preferences by preferencesDataStore("pendulum_settings")
class Preferences(private val context: Context) {
    private val completed = booleanPreferencesKey("onboarding_complete")
    private val language = stringPreferencesKey("language")
    private val songFavoriteIds = stringSetPreferencesKey("song_favorites_v1")
    private val animationFps = stringPreferencesKey("animation_frame_rate_v1")
    val animationFrameRate = context.preferences.data.map { AnimationFrameRate.decode(it[animationFps]) }
    suspend fun setAnimationFrameRate(value: AnimationFrameRate) {
        context.preferences.edit { it[animationFps] = value.name }
    }
    val onboarding = context.preferences.data.map { it[completed] ?: false }
    val locale = context.preferences.data.map { it[language] ?: "" }
    val songFavorites = context.preferences.data.map { SongCatalog.safeFavorites(it[songFavoriteIds] ?: emptySet()) }
    suspend fun toggleSongFavorite(id: String) {
        require(SongCatalog.find(id)!=null)
        context.preferences.edit { values ->
            val ids=values[songFavoriteIds] ?: emptySet()
            values[songFavoriteIds]=if(id in ids) ids-id else ids+id
        }
    }
    suspend fun complete() { context.preferences.edit { it[completed] = true } }
    suspend fun setLocale(tag: String) { context.preferences.edit { it[language] = tag } }
}

object CompositionCodec {
    fun encode(c: Composition): String = JSONObject().put("schemaVersion",c.schemaVersion)
        .put("balls",c.balls).put("bpm",c.bpm).put("delta",c.delta).put("root",c.root)
        .put("scale",c.scale.name).put("timbre",c.timbre.name).put("intensity",c.intensity).put("masterVolume",c.masterVolume)
        .put("pattern",c.pattern).put("palette",c.palette).put("register",c.register).put("motif",c.motif)
        .also { j ->
            c.arrangement?.let { j.put("arrangement",SongScoreCodec.encode(it)) }
            c.mixer?.let { j.put("mixer",LayerMixerCodec.encode(it)) }
        }.toString()
    fun decode(raw: String): Composition {
        val j=JSONObject(raw)
        return StoredComposition.decode(j.keys().asSequence().associateWith { j.get(it).toString() })
    }
}

@Entity(tableName="creations")
data class SavedCreation(
    @PrimaryKey val id: String,
    val title: String,
    val schemaVersion: Int,
    val createdAt: Long,
    val updatedAt: Long,
    val compositionJson: String
)
@Dao interface CreationDao {
    @Query("SELECT * FROM creations ORDER BY updatedAt DESC, id") fun observe(): Flow<List<SavedCreation>>
    @Query("SELECT * FROM creations WHERE id = :id") suspend fun get(id: String): SavedCreation?
    @Upsert suspend fun put(value: SavedCreation)
    @Query("UPDATE creations SET title = :title, updatedAt = :time WHERE id = :id")
    suspend fun rename(id: String, title: String, time: Long)
    @Query("DELETE FROM creations WHERE id = :id") suspend fun delete(id: String)
}
@Database(entities=[SavedCreation::class],version=1,exportSchema=true)
abstract class CreationDatabase : RoomDatabase() { abstract fun creations(): CreationDao }

interface CreationRepository {
    val creations: Flow<List<SavedCreation>>
    suspend fun save(id: String?, title: String, c: Composition): SavedCreation
    suspend fun rename(id: String, title: String)
    suspend fun delete(id: String)
}
class RoomCreationRepository(private val dao: CreationDao): CreationRepository {
    override val creations = dao.observe()
    override suspend fun save(id: String?, title: String, c: Composition): SavedCreation {
        require(title.trim().isNotEmpty() && title.length<=80)
        val old=id?.let { dao.get(it) }
        require(id==null || old!=null) // Never silently recreate a deleted project with an old ID.
        val now=System.currentTimeMillis()
        val value=SavedCreation(old?.id ?: UUID.randomUUID().toString(),title.trim(),1,
            old?.createdAt ?: now,now,CompositionCodec.encode(c))
        dao.put(value)
        return value
    }
    override suspend fun rename(id: String,title: String) {
        require(title.trim().isNotEmpty() && title.length<=80)
        dao.rename(id,title.trim(),System.currentTimeMillis())
    }
    override suspend fun delete(id: String) = dao.delete(id)
}
