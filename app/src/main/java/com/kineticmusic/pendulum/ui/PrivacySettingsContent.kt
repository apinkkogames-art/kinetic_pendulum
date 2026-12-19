package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.kineticmusic.pendulum.PendulumApplication
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.privacy.ConsentStage

@Composable internal fun PrivacySettingsContent() {
    val privacy = (LocalContext.current.applicationContext as PendulumApplication).privacy
    val consent by privacy.consent.state.collectAsStateWithLifecycle()
    Text(stringResource(R.string.privacy_local), color=Secondary, lineHeight=22.sp)
    Spacer(Modifier.height(18.dp))
    PremiumPanel(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(18.dp)) {
            Text(stringResource(R.string.privacy_google), color=Secondary, lineHeight=22.sp)

        }
    }
    Spacer(Modifier.height(16.dp))
    if (consent.privacyRequired) {
        StudioTextButton(onClick=privacy.consent::privacyOptions,
            enabled=!consent.formOpen && consent.stage != ConsentStage.UPDATING,
            modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)) { Text(stringResource(R.string.privacy_manage)) }
    } else Text(stringResource(R.string.privacy_ump_availability), color=Secondary, lineHeight=22.sp)
    if (consent.stage == ConsentStage.RECOVERABLE_ERROR) {
        Text(stringResource(R.string.privacy_consent_error), color=Secondary)
        StudioTextButton(onClick=privacy::retry, modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.privacy_retry)) }
    }
    Spacer(Modifier.height(16.dp))
    val context = LocalContext.current
    val policyUrl = stringResource(R.string.privacy_policy_url)
    StudioTextButton(onClick = {
        val connectivity = context.getSystemService(android.net.ConnectivityManager::class.java)
        val network = connectivity?.getNetworkCapabilities(connectivity.activeNetwork)
        if (network?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED) != true) {
            android.widget.Toast.makeText(context, R.string.privacy_policy_offline, android.widget.Toast.LENGTH_LONG).show()
            return@StudioTextButton
        }
        try {
            context.startActivity(android.content.Intent(android.content.Intent.ACTION_VIEW,
                android.net.Uri.parse(policyUrl)))
        } catch (_: android.content.ActivityNotFoundException) {
            android.widget.Toast.makeText(context, R.string.privacy_link_unavailable, android.widget.Toast.LENGTH_LONG).show()
        } catch (_: SecurityException) {
            android.widget.Toast.makeText(context, R.string.privacy_link_unavailable, android.widget.Toast.LENGTH_LONG).show()
        }
    }, modifier = Modifier.fillMaxWidth().heightIn(min=48.dp)) { Text(stringResource(R.string.privacy_policy_pending)) }
}

