# Kinetic Music: Pendulum

Native Android music studio with a pendulum visualizer, Composer, 19 motion patterns and templates, 20 instruments, 8 palettes, 12 songs, saved creations, WAV/MP4 export, and Hand/Face Music camera modes. The creative core works offline. Kotlin/Compose, OpenGL ES, Room and the existing audio engine remain in place.

## Redesign preview

- Android application ID: `aulorganization.pendulum.music`. The existing Kotlin namespace and Room schema are intentionally retained. This new ID installs as a **separate application**; Android does not migrate creations from an older package automatically.
- Composer includes **Tap tempo** beside the BPM slider. Tap at least twice; the recent four beats smooth the tempo, and a pause of more than two seconds starts a new measurement.
- Shared UI surfaces use true black with a mint-green/cyan neon gradient. The new circular orbit logo replaces the old triangular mark in the app shell and adaptive launcher. Home artwork and the Composer/Hand/Face video watermark follow the same colors. Existing renderer palettes, music, camera modes and export flows remain intact.
- App Open, Native and Interstitial ad formats use Google's demo ad units in **every** build variant. The manifest and SDK initialization use Google's sample AdMob app ID. These IDs are for development and review, and must be replaced with IDs registered for this new package before a store release.

## Build

Use a JDK 17 toolchain and Android SDK 36 with the repository's Gradle wrapper. On the owner's Windows machine:

```powershell
.\gradlew.bat :app:testDebugUnitTest :app:assembleDebug
```

The `release` variant is currently unsigned and also uses demo ads. Provide a new signing setup and production IDs for `aulorganization.pendulum.music` before publishing. The old app's release signing assumptions have been removed from the build. The existing consent and ad placement policy continues to apply.

Historical release handovers and archived reports under `docs/reports/` describe older application identities; they are evidence, not the current build configuration.
