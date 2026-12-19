package com.kineticmusic.pendulum.privacy

import org.junit.Assert.*
import org.junit.Test
import java.io.File

class Phase08aContractTest {
    private val app=File(".").canonicalFile.let { if(File(it,"src/main").exists()) it else File(it,"app") }
    @Test fun onlyApproved08bDemoUnitsAndNoLegacyApi() {
        val source=File(app,"src/main").walkTopDown().filter { it.isFile && it.extension in listOf("kt","xml") }.joinToString("\n") { it.readText() }
        val demoUnits = setOf("ca-app-pub-3940256099942544/9257395921", "ca-app-pub-3940256099942544/1033173712",
            "ca-app-pub-3940256099942544/2247696110")
        val build = File(app,"build.gradle.kts").readText()
        assertEquals(demoUnits, Regex("ca-app-pub-[0-9]+/[0-9]+").findAll(build.substringAfter("val demoUnits =").substringBefore("// Local owner")).map { it.value }.toSet())
        assertTrue(source.contains("BuildConfig.AD_UNIT_APP_OPEN"))
        assertTrue(source.contains("BuildConfig.AD_UNIT_NATIVE"))
        assertTrue(source.contains("BuildConfig.AD_UNIT_INTERSTITIAL"))
        assertFalse(source.contains("import com.google.android.gms.ads."))
        assertFalse(source.contains("Preloader."))
        assertFalse(File(app,"build.gradle.kts").readText().contains("com.google.android.gms:play-services-ads"))
    }
    @Test fun allEightPrivacyResourceSetsAreComplete() {
        val folders=listOf("values","values-de","values-fr","values-es","values-pt-rBR","values-ja","values-ko","values-b+zh+Hant")
        val keys=Regex("name=\"([^\"]+)\"").findAll(File(app,"src/main/res/values/strings_privacy.xml").readText()).map { it.groupValues[1] }.toSet()
        folders.forEach { folder ->
            val actual=Regex("name=\"([^\"]+)\"").findAll(File(app,"src/main/res/$folder/strings_privacy.xml").readText()).map { it.groupValues[1] }.toSet()
            assertEquals(folder,keys,actual)
        }
    }
    @Test fun sdkNeverCalledFromRealtimePipelines() {
        val root=File(app,"src/main/java/com/kineticmusic/pendulum")
        listOf("audio/AudioEngine.kt","gl/KineticGlScene.kt","hand/HandCameraSession.kt","face/FaceCameraSession.kt").forEach {
            val text=File(root,it).readText()
            assertFalse(it,text.contains("Firebase")); assertFalse(it,text.contains("MobileAds"))
        }
    }
}
