package com.kineticmusic.pendulum

import android.os.Build
import android.os.Bundle
import android.content.Intent
import android.content.IntentFilter
import android.content.BroadcastReceiver
import android.content.Context
import android.media.AudioManager
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import androidx.core.os.LocaleListCompat
import androidx.core.view.doOnPreDraw
import androidx.lifecycle.lifecycleScope
import com.kineticmusic.pendulum.ui.*
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.combine

class MainActivity: AppCompatActivity() {
    private val model: PendulumViewModel by viewModels { PendulumViewModel.factory(application as PendulumApplication) }
    private val unplug=object: BroadcastReceiver() {
        override fun onReceive(context: Context?,intent: Intent?) { model.engine.pause() }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        AppCompatDelegate.setDefaultNightMode(AppCompatDelegate.MODE_NIGHT_YES)
        super.onCreate(savedInstanceState)
        val privacy = (application as PendulumApplication).privacy
        // Prepare before the lazy ViewModel starts reading cached preferences;
        // otherwise a synchronous content-ready callback could be discarded.
        if(savedInstanceState==null) {
            privacy.ads.prepareStartup()
            privacy.newStartup()
        }
        lifecycleScope.launch {
            combine(model.state, model.exports.state, model.videoExports.state) { state, wav, mp4 ->
                state.route in listOf("home", "settings", "onboarding", "loading") && !model.engine.playing &&
                    !wav.visible && !mp4.visible && !model.exportGate.active
            }.collect { safe -> privacy.host(this@MainActivity,
                safe && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) }
        }
        lifecycleScope.launch { model.state.collect { privacy.route(it.route) } }
        // Lazy export controllers already exist on the ViewModel; observe only domain state.
        privacy.observeExports()
        volumeControlStream=AudioManager.STREAM_MUSIC
        @Suppress("DEPRECATION")
        window.apply { statusBarColor=android.graphics.Color.BLACK; navigationBarColor=android.graphics.Color.BLACK; isNavigationBarContrastEnforced=false }
        lifecycleScope.launch {
            val prefs=(application as PendulumApplication).preferences
            if (Build.VERSION.SDK_INT<33) {
                val tag=prefs.locale.first()
                if (AppCompatDelegate.getApplicationLocales().toLanguageTags()!=tag)
                    AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(tag))
            } else prefs.setLocale(AppCompatDelegate.getApplicationLocales().toLanguageTags())
        }
        setContent { PendulumApp(model,onExit={ finishAndRemoveTask() }) { tag ->
            model.engine.pause()
            lifecycleScope.launch {
                (application as PendulumApplication).preferences.setLocale(tag)
                AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(tag))
            }
        } }
        // Post from pre-draw so consent/optional vendor initialization starts only
        // after the first UI traversal, without adding a splash or delaying access.
        window.decorView.doOnPreDraw { window.decorView.post {
            privacy.firstFrameDrawn()
            privacy.ads.startupFirstFrame { model.startupFirstFrame() }
        } }
    }
    override fun onStart() {
        super.onStart()
        if (Build.VERSION.SDK_INT>=33) registerReceiver(unplug,IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),RECEIVER_NOT_EXPORTED)
        else @Suppress("DEPRECATION") registerReceiver(unplug,IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY))
    }
    override fun onResume() {
        super.onResume()
        (application as PendulumApplication).privacy.ads.attach(this) { model.engine.playing }
        (application as PendulumApplication).privacy.host(this,
            model.state.value.route in listOf("home", "settings", "loading", "onboarding") && !model.engine.playing &&
                !model.exports.state.value.visible && !model.videoExports.state.value.visible && !model.exportGate.active)
    }
    override fun onPause() { (application as PendulumApplication).privacy.ads.pause(this); (application as PendulumApplication).privacy.detach(this); model.engine.pause(); super.onPause() }
    override fun onUserLeaveHint() { (application as PendulumApplication).privacy.ads.userLeaving(); super.onUserLeaveHint() }
    override fun onDestroy() { (application as PendulumApplication).privacy.ads.destroy(this); super.onDestroy() }
    override fun onStop() {
        (application as PendulumApplication).privacy.ads.stopped(this)
        if (!isChangingConfigurations) { model.exports.cancel(background=true); model.videoExports.cancel(background=true) }
        unregisterReceiver(unplug); super.onStop()
    }
}
