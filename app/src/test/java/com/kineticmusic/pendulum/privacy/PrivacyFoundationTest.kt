package com.kineticmusic.pendulum.privacy

import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.launch
import org.junit.Assert.*
import org.junit.Test

class PrivacyFoundationTest {
    @Test fun returningUpdateUsesOnlySdkEligibilityAfterRequestAndDoesNotInventAForm() {
        var invoked=false
        var callback: ((Boolean)->Unit)?=null
        val d=object: ConsentDriver {
            override fun eligible(): Boolean { check(invoked); return true }
            override fun privacyRequired()=false
            override fun requiresForm()=false
            override fun update(done: (Boolean)->Unit) { invoked=true; callback=done }
            override fun form(options: Boolean, done: (Boolean)->Unit): Boolean = error("No required form")
        }
        val c=ConsentCoordinator(d);c.foregroundSafe(true);c.start()
        assertTrue(c.state.value.canRequestAds);callback!!(true)
        assertEquals(0,c.state.value.forms);assertFalse(c.state.value.formOpen)
        c.start(true);callback!!(true);assertEquals(2,c.state.value.updates)
        assertEquals(0,c.state.value.forms)
    }
    private class Ump : ConsentDriver {
        var grant = false; var required = false; var updates = 0; var forms = 0
        var update: ((Boolean)->Unit)? = null
        var form: ((Boolean)->Unit)? = null
        override fun eligible() = grant
        override fun privacyRequired() = required
        override fun update(done: (Boolean)->Unit) { updates++; update=done }
        override fun form(options: Boolean, done: (Boolean)->Unit): Boolean { forms++; form=done; return true }
    }
    private class Sink : TelemetrySink {
        val events = mutableListOf<SafeEvent>(); var failures=0; var starts=0; var stops=0
        var collected = TelemetryChoice()
        override fun collection(choice: TelemetryChoice) { collected=choice }
        override fun event(value: SafeEvent) { events+=value }
        override fun failure(category: FailureCategory) { failures++ }
        override fun trace(name: TraceName): TraceHandle { starts++; return object : TraceHandle { override fun stop() { stops++ } } }
    }
    @Test fun firstRunDeniedThenGrant() {
        val d=Ump(); val c=ConsentCoordinator(d)
        c.foregroundSafe(true); c.start(); assertFalse(c.state.value.canRequestAds)
        d.update!!(true); assertTrue(c.state.value.formOpen)
        d.grant=true; d.form!!(true); assertTrue(c.state.value.canRequestAds)
        assertEquals(ConsentStage.RESOLVED_CAN_REQUEST_ADS,c.state.value.stage)
    }
    @Test fun oneUpdatePerProcessAcrossRecreation() {
        val d=Ump(); val c=ConsentCoordinator(d)
        repeat(10) { c.foregroundSafe(it%2==0); c.start() }
        assertEquals(1,d.updates)
    }
    @Test fun previousValidStateOnOfflineError() {
        val d=Ump().apply { grant=true }; val c=ConsentCoordinator(d)
        c.start(); assertTrue(c.state.value.canRequestAds)
        d.update!!(false); assertTrue(c.state.value.canRequestAds)
        assertEquals(ConsentStage.RECOVERABLE_ERROR,c.state.value.stage)
    }
    @Test fun offlineWithoutGrantStaysDisabled() {
        val d=Ump(); val c=ConsentCoordinator(d); c.start(); d.update!!(false)
        assertFalse(c.state.value.canRequestAds); assertEquals(0,d.forms)
    }
    @Test fun stalledNetworkDoesNotBlockCaller() {
        val d=Ump(); val c=ConsentCoordinator(d); c.start()
        assertEquals(ConsentStage.UPDATING,c.state.value.stage); assertEquals(0,d.forms)
    }
    @Test fun duplicateCallbacksDoNotDoubleForm() {
        val d=Ump(); val c=ConsentCoordinator(d); c.foregroundSafe(true); c.start()
        repeat(3) { d.update!!(true) }; assertEquals(1,d.forms)
        repeat(3) { d.form!!(true) }; assertFalse(c.state.value.formOpen)
    }
    @Test fun deferFormDuringCriticalSession() {
        val d=Ump(); val c=ConsentCoordinator(d); c.start(); d.update!!(true)
        assertEquals(0,d.forms); c.foregroundSafe(true); assertEquals(1,d.forms)
    }
    @Test fun requiredPrivacyReopensAndRevokes() {
        val d=Ump().apply { grant=true; required=true }; val c=ConsentCoordinator(d)
        c.foregroundSafe(true); c.start(); d.update!!(true); d.form!!(true)
        c.privacyOptions(); c.privacyOptions(); assertEquals(2,d.forms)
        d.grant=false; d.form!!(true); assertFalse(c.state.value.canRequestAds)
    }
    @Test fun notRequiredHasNoDeadPrivacyForm() {
        val d=Ump(); val c=ConsentCoordinator(d); c.foregroundSafe(true); c.start(); d.update!!(false)
        c.privacyOptions(); assertEquals(0,d.forms)
    }
    @Test fun retryRejectsStaleCallback() {
        val d=Ump(); val c=ConsentCoordinator(d); c.start(); val stale=d.update!!
        stale(false); c.start(true); stale(true); assertEquals(ConsentStage.UPDATING,c.state.value.stage)
        d.update!!(false); assertEquals(2,d.updates)
    }
    @Test fun disposeIgnoresOutstandingCallbacks() {
        val d=Ump(); val c=ConsentCoordinator(d); c.start(); c.dispose(); d.grant=true; d.update!!(true)
        assertFalse(c.state.value.canRequestAds); c.start(true); assertEquals(1,d.updates)
    }
    @Test fun newProcessUpdatesAgain() {
        val d=Ump(); ConsentCoordinator(d).start(); ConsentCoordinator(d).start(); assertEquals(2,d.updates)
    }
    @Test fun adsOnlyOnceAfterAllGates() = runBlocking {
        var calls=0; val c=AdSdkInitializationCoordinator(object : AdsSdkGateway { override suspend fun initialize() { calls++ } })
        c.update(false,true,true); c.update(true,false,true); c.update(true,true,false); assertEquals(0,calls)
        repeat(10) { c.update(true,true,true) }; assertEquals(1,calls); assertEquals(AdsState.READY,c.state)
    }
    @Test fun adsFailureIsBounded() = runBlocking {
        var calls=0; val c=AdSdkInitializationCoordinator(object : AdsSdkGateway { override suspend fun initialize() { calls++; error("sdk") } })
        repeat(3) { c.update(true,true,true) }; assertEquals(1,calls); assertEquals(AdsState.FAILED,c.state)
    }
    @Test fun noAdsInitializationAfterDispose() = runBlocking {
        var calls=0; val c=AdSdkInitializationCoordinator(object : AdsSdkGateway { override suspend fun initialize() { calls++ } })
        c.dispose(); c.update(true,true,true); assertEquals(0,calls); assertEquals(AdsState.DISABLED,c.state)
    }
    @Test fun revokedDuringInitializationCannotBecomeReady() = runBlocking {
        val started=kotlinx.coroutines.CompletableDeferred<Unit>(); val finish=kotlinx.coroutines.CompletableDeferred<Unit>()
        val c=AdSdkInitializationCoordinator(object : AdsSdkGateway { override suspend fun initialize() { started.complete(Unit); finish.await() } })
        val pending=kotlinx.coroutines.CoroutineScope(kotlin.coroutines.coroutineContext).launch { c.update(true,true,true) }
        started.await(); c.update(true,false,true); finish.complete(Unit); pending.join()
        assertEquals(AdsState.CONSENT_PENDING,c.state); c.update(true,true,true); assertEquals(AdsState.READY,c.state)
    }
    @Test fun telemetryDefaultDenied() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.event(SafeEvent(ProductEvent.COMPOSER_OPEN)); g.failure(FailureCategory.EXPORT_FAILED)
        assertTrue(s.events.isEmpty()); assertEquals(0,s.failures); assertEquals(0L,g.dispatchedEvents)
    }
    @Test fun independentChoicesAndRevocation() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(true,false))
        g.event(SafeEvent(ProductEvent.COMPOSER_OPEN)); g.failure(FailureCategory.EXPORT_FAILED)
        assertEquals(1,s.events.size); assertEquals(0,s.failures)
        assertEquals(1L,g.dispatchedEvents)
        g.collection(TelemetryChoice(false,true)); g.event(SafeEvent(ProductEvent.COMPOSER_OPEN)); g.failure(FailureCategory.EXPORT_FAILED)
        assertEquals(1,s.events.size); assertEquals(1,s.failures)
    }
    @Test fun missingConfigCannotCollectEvenOptedIn() {
        val s=Sink(); val g=TelemetryGateway(s,false); g.collection(TelemetryChoice(true,true))
        g.event(SafeEvent(ProductEvent.SONG_SAVE)); assertTrue(s.events.isEmpty()); assertEquals(TelemetryChoice(),s.collected)
    }
    @Test fun traceClosesOnceIncludingRevocation() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(false,true))
        val t=g.trace(TraceName.APP_START); g.collection(TelemetryChoice()); t.stop(); assertEquals(1,s.stops)
    }
    @Test fun verifiedExportSuccessOnlyOnce() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(true,true)); val x=ExportTelemetry(g,ExportType.WAV)
        repeat(4) { x.stage(true) }; repeat(4) { x.stage(false,Outcome.SUCCESS,true) }
        assertEquals(listOf(ProductEvent.EXPORT_BEGIN,ProductEvent.EXPORT_SUCCESS),s.events.map { it.event }); assertEquals(1,s.stops)
    }
    @Test fun unverifiedSuccessCannotLogSuccess() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(true)); val x=ExportTelemetry(g,ExportType.MP4)
        x.stage(true); x.stage(false,Outcome.SUCCESS,false); assertEquals(1,s.events.size)
    }
    @Test fun cancelAndErrorAreDistinct() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(true,true)); val x=ExportTelemetry(g,ExportType.WAV)
        x.stage(true); x.stage(false,Outcome.CANCELLED); x.stage(true); x.stage(false,Outcome.FAILED)
        assertEquals(listOf(Outcome.CANCELLED,Outcome.FAILED),s.events.filter { it.event==ProductEvent.EXPORT_FAILURE }.map { it.outcome })
        assertEquals(1,s.failures)
    }
    @Test fun safeSchemaHasNoFreeformPayload() {
        assertTrue(SafeEvent::class.java.declaredFields.filterNot { it.isSynthetic || java.lang.reflect.Modifier.isStatic(it.modifiers) }.all { it.type.isEnum })
        assertTrue(ProductEvent.entries.none { it.name.startsWith("AD_") })
    }
    @Test fun abandonedExportClosesTraceWithoutInventingSuccess() {
        val s=Sink(); val g=TelemetryGateway(s,true); g.collection(TelemetryChoice(true,true)); val x=ExportTelemetry(g,ExportType.WAV)
        x.stage(true); x.stage(false); x.stage(true); x.stage(false,Outcome.SUCCESS,true)
        assertEquals(2,s.starts); assertEquals(2,s.stops)
        assertEquals(1,s.events.count { it.event==ProductEvent.EXPORT_SUCCESS })
    }
    @Test fun delayedFormAfterBackgroundRetriesWhenSafe() {
        val d=Ump(); val c=ConsentCoordinator(d); c.foregroundSafe(true); c.start(); d.update!!(true)
        c.foregroundSafe(false); d.form!!(false); assertFalse(c.state.value.formOpen)
        c.foregroundSafe(true); assertEquals(2,d.forms); d.form!!(true)
        assertEquals(ConsentStage.RESOLVED_NO_ADS,c.state.value.stage)
    }
}
