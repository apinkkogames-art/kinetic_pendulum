param([string]$Serial = 'emulator-5556')
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location -LiteralPath $taskRoot
$env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-17.0.20.8-hotspot'
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
if ($Serial -notlike 'emulator-*') { throw 'This QA script is limited to an emulator.' }
$devices = & $adb devices
if (-not ($devices -match "^$([regex]::Escape($Serial))\s+device")) { throw 'Verified emulator is not connected.' }
& .\gradlew.bat --no-daemon -PkineticIsolatedQa=true -PkineticConsentQa=true -PkineticOwnerDebugApk=true :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:lintDebug
if ($LASTEXITCODE -ne 0) { throw 'Gradle verification failed.' }
& $adb -s $Serial install -r app\build\outputs\apk\debug\app-debug.apk
if ($LASTEXITCODE -ne 0) { throw 'QA APK installation failed.' }
& $adb -s $Serial install -r -t app\build\outputs\apk\androidTest\debug\app-debug-androidTest.apk
if ($LASTEXITCODE -ne 0) { throw 'QA runner installation failed.' }
& $adb -s $Serial shell am instrument -w com.akrh.mlb_guide.fixr3qa.test/com.kineticmusic.pendulum.FixR3Verification
# Results include actual SDK NO_FILL/partial serving. Never clears data,
# resets consent/history or uninstalls any package.
