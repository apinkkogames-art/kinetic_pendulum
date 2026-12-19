package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.os.Bundle
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import com.kineticmusic.pendulum.video.RecordingShare
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.flow.first
import org.json.JSONObject
import java.io.File

/** Fresh new-package sandbox only. Never reads or copies another app's data. */
class IdentityMigrationVerification : Instrumentation() {
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); start() }
    private fun await(label: String, ready: () -> Boolean) {
        val end = android.os.SystemClock.elapsedRealtime() + 30_000
        while (!ready()) { check(android.os.SystemClock.elapsedRealtime() < end) { label }; Thread.sleep(100) }
    }
    override fun onStart() {
        val out = JSONObject()
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY)
            check(targetContext.packageName == "com.arkhdev.kineticpendulum.monetizationqa")
            check(targetContext.packageName == BuildConfig.APPLICATION_ID)
            check(BuildConfig.ADMOB_APP_ID == "ca-app-pub-3940256099942544~3347511713")
            check(listOf(BuildConfig.AD_UNIT_APP_OPEN, BuildConfig.AD_UNIT_NATIVE, BuildConfig.AD_UNIT_INTERSTITIAL)
                .all { it.startsWith("ca-app-pub-3940256099942544/") })
            val activity = startActivitySync(Intent(targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            val app = activity.application as PendulumApplication
            lateinit var vm: PendulumViewModel
            runOnMainSync { vm = ViewModelProvider(activity)[PendulumViewModel::class.java] }
            await("startup") { vm.state.value.route != "loading" }
            runOnMainSync { if (vm.state.value.route == "onboarding") vm.completeOnboarding() }
            await("home after onboarding") { vm.state.value.route == "home" }
            check(app.privacy.status.value == "DISABLED")
            check(!app.privacy.telemetry.configured)
            check(runCatching { Class.forName("com.google.firebase.FirebaseApp") }.isFailure)
            check(!app.privacy.choice.value.analytics && !app.privacy.choice.value.diagnostics)
            check(targetContext.getString(R.string.privacy_policy_url) == "https://sites.google.com/view/kineticmelody")
            check(targetContext.getString(R.string.developer_name) == "Arkh Dev")
            check(targetContext.getString(R.string.developer_email) == "akrh.dev08@gmail.com")
            out.put("remote_reporting_removed", true)
                .put("default_telemetry_off", true).put("package", targetContext.packageName)
                .put("database_path", targetContext.getDatabasePath("creations.db").path)
                .put("app_private_data_path", targetContext.dataDir.path)
            check(targetContext.getString(R.string.app_name) == "Kinetic Music: Pendulum")
            runOnMainSync { vm.openNew(Composition(bpm=107, masterVolume=20)); vm.engine.play() }
            await("live playback") { vm.engine.playing }
            Thread.sleep(750)
            runOnMainSync { vm.engine.pause() }
            await("paused playback") { !vm.engine.playing }
            out.put("play_pause", true)
            // FileProvider URI/readability test uses only a temporary, app-created file.
            val source = File.createTempFile("identity_r3_", ".mp4", targetContext.cacheDir)
            try {
                source.writeBytes(byteArrayOf(1, 3, 3, 7))
                val uri = RecordingShare.prepare(targetContext, source)
                check(uri.authority == targetContext.packageName + ".recordings")
                check(targetContext.contentResolver.openInputStream(uri)!!.use { it.readBytes() }.contentEquals(source.readBytes()))
                out.put("provider_uri", uri.toString()).put("provider_verified_read", true)
                // Only remove the known test copy, never arbitrary exports.
                targetContext.contentResolver.delete(uri, null, null)
            } finally { source.delete() }
            runBlocking {
                val before = app.repository.creations.first().map { it.id }.toSet()
                val composition = Composition(bpm=107, masterVolume=37)
                val saved = app.repository.save(null, "IDENTITY_R3_QA_"+System.currentTimeMillis(), composition)
                try {
                    check(app.repository.creations.first().first { it.id == saved.id }.compositionJson == saved.compositionJson)
                    app.repository.rename(saved.id, "IDENTITY_R3_QA_RENAMED")
                    val reopened = app.repository.creations.first().first { it.id == saved.id }
                    check(reopened.title == "IDENTITY_R3_QA_RENAMED")
                    check(com.kineticmusic.pendulum.data.CompositionCodec.decode(reopened.compositionJson) == composition)
                } finally { app.repository.delete(saved.id) }
                check(app.repository.creations.first().map { it.id }.toSet() == before)
                out.put("save_reopen_rename_delete", true).put("only_known_qa_id_deleted", true)
            }
            out.put("instruments", Timbre.programs.size).put("legacy_instrument_aliases", Timbre.entries.size-Timbre.programs.size)
                .put("patterns", AnimationPattern.entries.size).put("templates", TemplateCatalog.entries.size)
                .put("palettes", ColorPalette.entries.size).put("songs", SongCatalog.entries.size)
                .put("model", android.os.Build.MODEL).put("api", android.os.Build.VERSION.SDK_INT)
                .put("ump_stage", app.privacy.consent.state.value.stage.name)
                .put("ump_updates", app.privacy.consent.state.value.updates)
                .put("ump_can_request_ads", app.privacy.consent.state.value.canRequestAds)
                .put("ump_forms", app.privacy.umpFormShowCalls).put("status", "PASS_EXECUTED_IDENTITY_ASSERTIONS")
            runOnMainSync { vm.navigate("home"); activity.finish() }
        } catch (e: Throwable) { out.put("status", "FAIL").put("error", android.util.Log.getStackTraceString(e)) }
        File(targetContext.getExternalFilesDir(null), "identity_migration_final/result.json").apply { parentFile!!.mkdirs(); writeText(out.toString(2)) }
        finish(if (out.optString("status").startsWith("PASS")) 0 else 1, Bundle().apply { putString("stream", out.toString()) })
    }
}
