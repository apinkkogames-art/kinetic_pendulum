package com.kineticmusic.pendulum.ui

import androidx.lifecycle.*
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.kineticmusic.pendulum.*
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.data.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.gl.VisualFrameStatus
import com.kineticmusic.pendulum.visual.AnimationFrameRate
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import org.json.JSONObject

data class EditorState(
    val route: String="loading",val composition: Composition=Composition(),
    val title: String="",val id: String?=null,val dirty: Boolean=false,
    val tab: Int=0,val returnRoute: String="home",val origin: String="home"
)
class PendulumViewModel(private val app: PendulumApplication,private val handle: SavedStateHandle): ViewModel() {
    val engine=AudioEngine(app)
    val exports=app.wavExports
    val videoExports=app.mp4Exports
    val exportGate=app.exportGate
    fun exportMp4() { videoExports.start(state.value.composition, engine::pause) }
    // Explicit foreground export policy: preserve playback position, resume by Play.
    fun exportWav() { exports.start(state.value.composition, engine::pause) }
    private var restoreFailed=false
    private fun restore(): EditorState = runCatching {
        val j=JSONObject(handle.get<String>("editor") ?: error("empty"))
        EditorState(j.getString("route"),CompositionCodec.decode(j.getString("composition")),
            j.getString("title"),j.optString("id").takeIf { it.isNotBlank() },j.getBoolean("dirty"),
            j.getInt("tab"),j.getString("returnRoute"),j.getString("origin"))
    }.getOrElse {
        if(handle.get<String>("editor")!=null) {
            handle["unreadableEditor"]=handle.get<String>("editor")
            restoreFailed=true
        }
        EditorState(route=if(restoreFailed) "creations" else "loading")
    }
    private val mutable=MutableStateFlow(restore())
    val state=mutable.asStateFlow()
    private val errorMutable=MutableStateFlow<Int?>(if(restoreFailed) R.string.song_restore_error else null)
    val error=errorMutable.asStateFlow()
    val creations=app.repository.creations.catch { errorMutable.value=R.string.open_error; emit(emptyList()) }
        .stateIn(viewModelScope,SharingStarted.WhileSubscribed(5000),emptyList())
    val busy=MutableStateFlow(false)
    val animationFrameRate=app.preferences.animationFrameRate
        .catch { errorMutable.value=R.string.preferences_error;emit(AnimationFrameRate.AUTO) }
        .stateIn(viewModelScope,SharingStarted.Eagerly,AnimationFrameRate.AUTO)
    private val visualMutable=MutableStateFlow(VisualFrameStatus())
    val visualFrameStatus=visualMutable.asStateFlow()
    fun visualMetrics(value: VisualFrameStatus) { visualMutable.value=value }
    fun animationFrameRate(value: AnimationFrameRate) { viewModelScope.launch {
        try { app.preferences.setAnimationFrameRate(value) }
        catch (_: Exception) { errorMutable.value=R.string.preferences_error }
    } }
    val songFavorites=app.preferences.songFavorites.catch { errorMutable.value=R.string.preferences_error;emit(emptySet()) }
        .stateIn(viewModelScope,SharingStarted.Eagerly,emptySet())
    val selectedSong=MutableStateFlow<String?>(null)
    val previewSongId=MutableStateFlow<String?>(null)
    fun songDetail(id: String) {
        if(SongCatalog.find(id)==null) return
        engine.reset();previewSongId.value=null;selectedSong.value=id
        change { it.copy(route="song") }
    }
    fun favoriteSong(id: String) { viewModelScope.launch {
        try { app.preferences.toggleSongFavorite(id) } catch (_: Exception) { errorMutable.value=R.string.preferences_error }
    } }
    private var previewSession: String? = null
    private var boundaryPending = false
    fun previewSong(song: SongDefinition) {
        if(exportGate.active) return
        if (!engine.playing || previewSongId.value != song.id)
            app.privacy.telemetry.event(com.kineticmusic.pendulum.privacy.SafeEvent(
                com.kineticmusic.pendulum.privacy.ProductEvent.SONG_PREVIEW, com.kineticmusic.pendulum.privacy.Feature.SONGS))
        if(previewSongId.value==song.id && engine.positionNanos()<song.score.durationNanos(song.defaults.bpm)) {
            if(engine.playing) engine.pause() else engine.play()
        } else { previewSession=java.util.UUID.randomUUID().toString(); previewSongId.value=song.id;engine.playSongPreview(song.defaults) }
    }
    private fun takePreviewWork(): String? {
        val id = previewSession.takeIf { previewSongId.value != null && engine.positionNanos() >= 5_000_000_000L }
        previewSession=null
        return id
    }
    fun stopSongPreview() { engine.reset(); previewSongId.value=null }
    fun useSong(song: SongDefinition,title: String) {
        previewSongId.value=null
        openNew(song.defaults.copy(arrangement=SongScoreCodec.decode(SongScoreCodec.encode(song.score))),title)
    }
    private var startupFrameReady=false
    private var startupTarget: String?=null
    fun startupFirstFrame() {
        startupFrameReady=true
        startupTarget?.let { target -> startupTarget=null;if(state.value.route=="loading") change { it.copy(route=target) } }
    }
    private fun startupReady(target: String) {
        if(state.value.route!="loading") return
        app.privacy.ads.startupContentReady {
            if(startupFrameReady) change { it.copy(route=target) } else startupTarget=target
        }
    }
    init {
        engine.configure(state.value.composition)
        viewModelScope.launch {
            try {
                // 5s is a failure ceiling (~9x the observed POCO ~0.5s local
                // startup), never a minimum dwell or an ad readiness wait.
                val completed=kotlinx.coroutines.withTimeout(5_000) {
                    val onboarded=app.preferences.onboarding.first()
                    app.privacy.ads.startupOnboarding(onboarded)
                    kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                        com.airbnb.lottie.LottieCompositionFactory.fromRawResSync(app, com.kineticmusic.pendulum.R.raw.export_loading_premium)
                    }
                    onboarded
                }
                startupReady(if(completed) "home" else "onboarding")
            } catch (_: Exception) { startupReady("home"); errorMutable.value=R.string.preferences_error }
        }
    }
    private fun change(block: (EditorState)->EditorState) {
        val s=block(mutable.value); mutable.value=s
        handle["editor"]=JSONObject().put("route",s.route).put("composition",CompositionCodec.encode(s.composition))
            .put("title",s.title).put("id",s.id ?: "").put("dirty",s.dirty).put("tab",s.tab)
            .put("returnRoute",s.returnRoute).put("origin",s.origin).toString()
    }
    fun clearError() { errorMutable.value=null }
    fun navigate(route: String) {
        if (state.value.route == route || boundaryPending) return
        val source=state.value.route
        val work=if(source in listOf("songs","song") && route=="home") takePreviewWork() else null
        engine.pause()
        if(source in listOf("songs","song")) stopSongPreview()
        val proceed = { change { it.copy(route=route,returnRoute=if(route=="settings") it.route else "home") }; boundaryPending=false }
        if(work==null) proceed() else {
            boundaryPending=true
            viewModelScope.launch {
                repeat(50) { if(engine.playing) delay(10) }
                app.privacy.ads.completedWork(work); app.privacy.ads.normalBoundary(work,route,proceed)
            }
        }
    }
    private fun backTransition(destination: String, commit: ()->Unit) {
        val source=state.value.route
        if (source==destination || boundaryPending || exportGate.active) return
        boundaryPending=true
        engine.pause()
        if(source in listOf("song","songs")) stopSongPreview()
        viewModelScope.launch {
            // Only wait for the existing audio release tail, never creative loading.
            repeat(50) { if(engine.playing) delay(10) }
            app.privacy.ads.navigationBoundary(source,destination) {
                if(state.value.route==source) commit()
                boundaryPending=false
            }
        }
    }
    fun backHome() = backTransition("home") { change { it.copy(route="home") } }
    fun songBack() = backTransition("songs") { change { it.copy(route="songs") } }
    fun settingsBack() = backTransition(state.value.returnRoute) { change { it.copy(route=it.returnRoute) } }
    fun completeOnboarding() { viewModelScope.launch {
        try {
            app.preferences.complete()
            app.privacy.ads.startupOnboarding(true)
            val target=handle.remove<String>("onboardingReturn") ?: "home"
            change { it.copy(route=target) }
        }
        catch (_: Exception) { errorMutable.value=R.string.preferences_error }
    } }
    fun replayOnboarding() {
        handle["onboardingReturn"]="settings"
        change { it.copy(route="onboarding") }
    }
    fun openNew(c: Composition=Composition(),title: String="") {
        scoreHistory=null;scoreMessage.value=null
        handle["adComposerSession"]=java.util.UUID.randomUUID().toString()
        handle["adComposerConsumed"]=false
        engine.reset(); engine.configure(c)
        change { EditorState("composer",c,title,dirty=true,origin=it.route) }
    }
    fun reopen(value: SavedCreation) {
        try {
            scoreHistory=null;scoreMessage.value=null
            val c=CompositionCodec.decode(value.compositionJson)
            handle["adComposerSession"]=java.util.UUID.randomUUID().toString()
            handle["adComposerConsumed"]=false
            engine.reset(); engine.configure(c)
            change { EditorState("composer",c,value.title,value.id,origin="creations") }
        } catch (_: Exception) { errorMutable.value=R.string.open_error }
    }
    private var draftCheckpoint: Job?=null
    private var scoreHistory: ScoreHistory?=null
    val scoreMessage=MutableStateFlow<String?>(null)
    val canUndoScore get()=scoreHistory?.canUndo==true
    val canRedoScore get()=scoreHistory?.canRedo==true
    private fun history(): ScoreHistory {
        val score=checkNotNull(state.value.composition.arrangement)
        return scoreHistory?.takeIf { it.current==score } ?: ScoreHistory(score).also { scoreHistory=it }
    }
    fun openArrangement() {
        if(exportGate.active || state.value.composition.arrangement==null) return
        engine.pause();history();change { it.copy(route="arrangement") }
    }
    fun createArrangement() {
        if(exportGate.active) return
        engine.pause();edit(state.value.composition.copy(arrangement=ScoreEdits.blank()))
        scoreHistory=null;openArrangement()
    }
    fun arrangementBack() = backTransition("composer") { change { it.copy(route="composer") } }
    fun scoreEdit(operation: (SongArrangement)->SongArrangement) {
        if(exportGate.active) return
        try {
            val h=history()
            if(h.edit(operation)) { engine.reset();edit(state.value.composition.copy(arrangement=h.current)) }
            scoreMessage.value=null
        } catch(e: IllegalArgumentException) { scoreMessage.value=e.message ?: "Invalid score edit." }
    }
    fun undoScore() {
        if(exportGate.active) return
        val h=history();if(h.undo()) { engine.reset();edit(state.value.composition.copy(arrangement=h.current)) }
    }
    fun redoScore() {
        if(exportGate.active) return
        val h=history();if(h.redo()) { engine.reset();edit(state.value.composition.copy(arrangement=h.current)) }
    }
    fun auditionScore() {
        if(!exportGate.active) engine.playSongPreview(state.value.composition)
    }
    fun preview(c: Composition) {
        mutable.value=mutable.value.copy(composition=c,dirty=true)
        engine.preview(c)
        if(draftCheckpoint?.isActive!=true) draftCheckpoint=viewModelScope.launch {
            delay(150); change { it }
        }
    }
    fun commitEdit() {
        change { it.copy(dirty=true) }
        android.util.Log.d("PendulumLive","commit balls=${state.value.composition.balls} bpm=${state.value.composition.bpm} delta=${state.value.composition.delta}")
    }
    fun edit(c: Composition) { preview(c); commitEdit() }
    fun tab(value: Int) { change { it.copy(tab=value) } }
    fun leaveEditor() = backTransition(state.value.origin) { change { it.copy(route=it.origin,dirty=false) } }
    fun finishSavedSession() {
        val current = state.value
        if (current.dirty || current.id == null || current.route != "composer") { leaveEditor(); return }
        engine.pause()
        if(boundaryPending) return
        handle["adComposerConsumed"]=true
        val session = handle.get<String>("adComposerSession") ?: java.util.UUID.randomUUID().toString().also { handle["adComposerSession"]=it }
        app.privacy.ads.completedWork(session)
        leaveEditor()
    }
    fun save(title: String,copy: Boolean,done: () -> Unit) {
        if (busy.value) return
        val snapshot=state.value
        viewModelScope.launch {
            busy.value=true
            try {
                val value=app.repository.save(if(copy) null else snapshot.id,title,snapshot.composition)
                app.privacy.telemetry.event(com.kineticmusic.pendulum.privacy.SafeEvent(
                    com.kineticmusic.pendulum.privacy.ProductEvent.SONG_SAVE, com.kineticmusic.pendulum.privacy.Feature.COMPOSER))
                change { it.copy(id=value.id,title=value.title,dirty=it.composition!=snapshot.composition) }
                done()
            } catch (_: Exception) { errorMutable.value=R.string.save_error }
            finally { busy.value=false }
        }
    }
    fun rename(value: SavedCreation,title: String,done: () -> Unit) { viewModelScope.launch {
        try { app.repository.rename(value.id,title); done() }
        catch (_: Exception) { errorMutable.value=R.string.save_error }
    } }
    fun delete(value: SavedCreation) { viewModelScope.launch {
        try { app.repository.delete(value.id) } catch (_: Exception) { errorMutable.value=R.string.delete_error }
    } }
    override fun onCleared() { engine.close() }
    companion object {
        fun factory(app: PendulumApplication)=viewModelFactory { initializer { PendulumViewModel(app,createSavedStateHandle()) } }
    }
}
