# FINAL R3: physical USB device only. This compatibility filename never starts an emulator.
param(
    [string]$Serial = 'df286ab3',
    [string]$ApkPath = (Join-Path $PSScriptRoot 'app\build\outputs\apk\debug\app-debug.apk'),
    [switch]$LaunchOnly
)
$ErrorActionPreference = 'Stop'
if ($Serial -like 'emulator-*') { throw 'Use the physical POCO USB serial.' }
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
$appId = 'com.arkhdev.kineticpendulum'
$activity = 'com.kineticmusic.pendulum.MainActivity'
if ((& $adb -s $Serial get-state) -ne 'device') { throw 'Physical device not authorized/connected.' }
if (-not $LaunchOnly) {
    $aapt = Join-Path $env:LOCALAPPDATA 'Android\Sdk\build-tools\36.0.0\aapt.exe'
    $badging = & $aapt dump badging $ApkPath
    if ($badging[0] -notmatch "^package: name='com\.arkhdev\.kineticpendulum'") { throw 'APK identity mismatch.' }
    if ($badging -notcontains 'application-debuggable') { throw 'Only the demo debug APK may be installed for local QA.' }
    & $adb -s $Serial install -r -t $ApkPath
    if ($LASTEXITCODE -ne 0) { throw 'Install failed. Do not uninstall or clear data.' }
}
& $adb -s $Serial shell am start -W -n "$appId/$activity"
if ($LASTEXITCODE -ne 0) { throw 'Launch failed.' }
