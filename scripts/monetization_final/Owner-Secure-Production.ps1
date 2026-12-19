# Existing owner upload key ONLY. Passwords belong in this local concealed dialog, never chat.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$projectPath = 'D:\PROJECT\KINETIC_PENDULUM'
$deliveryPath = Join-Path $projectPath 'handover\monetization_final'
$evidencePath = Join-Path $deliveryPath 'evidence_optional'
$keyPath = 'D:\SECURE_ANDROID_KEYS\KINETIC_PENDULUM\kinetic_pendulum_upload.jks'
$certPath = 'D:\SECURE_ANDROID_KEYS\KINETIC_PENDULUM\kinetic_pendulum_upload_cert.pem'
$expectedFingerprint = '0E90424C7C9BD44548EF35B81A3143F5FECB8AB6D4B9D88E6627EE2C1CC95562'
New-Item -ItemType Directory -Force -Path $evidencePath | Out-Null
$statusPath = Join-Path $evidencePath 'secure_build_status.json'
function Set-BuildStatus([string]$state, [string]$message) {
    @{state=$state;message=$message} | ConvertTo-Json | Set-Content -LiteralPath $statusPath -Encoding UTF8
}
if (!(Test-Path -LiteralPath $keyPath) -or !(Test-Path -LiteralPath $certPath)) { throw 'Existing owner JKS and public PEM are required. No new key will be created.' }
$certificate = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2($certPath)
$sha = [Security.Cryptography.SHA256]::Create()
try { $actualFingerprint = [BitConverter]::ToString($sha.ComputeHash($certificate.RawData)).Replace('-','') } finally { $sha.Dispose(); $certificate.Dispose() }
if ($actualFingerprint -cne $expectedFingerprint) { throw 'Existing public certificate fingerprint mismatch.' }
$names = @('KINETIC_UPLOAD_STORE','KINETIC_UPLOAD_ALIAS','KINETIC_UPLOAD_STORE_PASSWORD','KINETIC_UPLOAD_KEY_PASSWORD','KINETIC_AD_UNIT_APP_OPEN','KINETIC_AD_UNIT_NATIVE','KINETIC_AD_UNIT_INTERSTITIAL')
$oldMetadataPath = Join-Path $projectPath 'handover\phase_08c\evidence_optional\upload_key_verification.json'
$oldMetadata = if (Test-Path -LiteralPath $oldMetadataPath) { [IO.File]::ReadAllBytes($oldMetadataPath) } else { $null }
$form = $null
$storeBox = $null
$keyBox = $null
try {
    if ([string]::IsNullOrEmpty($env:KINETIC_UPLOAD_STORE_PASSWORD) -or [string]::IsNullOrEmpty($env:KINETIC_UPLOAD_KEY_PASSWORD)) {
        Set-BuildStatus 'AWAITING_LOCAL_CONCEALED_INPUT' 'Enter credentials only in the local masked dialog. No credentials are recorded.'
        Add-Type -AssemblyName System.Windows.Forms
        Add-Type -AssemblyName System.Drawing
        $form = New-Object Windows.Forms.Form
        $form.Text = 'Pendulum FINAL MONETIZATION 4s - FINAL upload key'
        $form.Size = New-Object Drawing.Size(540,295)
        $form.StartPosition = 'CenterScreen'
        $form.TopMost = $true
        $form.FormBorderStyle = 'FixedDialog'
        $form.MaximizeBox = $false
        $intro = New-Object Windows.Forms.Label
        $intro.Text = "FINAL MONETIZATION: build lokal saja; tanpa install / iklan / upload Play.`r`nMasukkan sandi keystore lama. Jangan kirim sandi di chat."
        $intro.Location = New-Object Drawing.Point(18,18)
        $intro.Size = New-Object Drawing.Size(490,44)
        $form.Controls.Add($intro)
        $label1 = New-Object Windows.Forms.Label
        $label1.Text = 'JKS store password'
        $label1.Location = New-Object Drawing.Point(18,78)
        $label1.Size = New-Object Drawing.Size(175,24)
        $form.Controls.Add($label1)
        $storeBox = New-Object Windows.Forms.TextBox
        $storeBox.Location = New-Object Drawing.Point(200,76)
        $storeBox.Size = New-Object Drawing.Size(300,26)
        $storeBox.UseSystemPasswordChar = $true
        $form.Controls.Add($storeBox)
        $label2 = New-Object Windows.Forms.Label
        $label2.Text = 'Key password'
        $label2.Location = New-Object Drawing.Point(18,120)
        $label2.Size = New-Object Drawing.Size(175,24)
        $form.Controls.Add($label2)
        $keyBox = New-Object Windows.Forms.TextBox
        $keyBox.Location = New-Object Drawing.Point(200,118)
        $keyBox.Size = New-Object Drawing.Size(300,26)
        $keyBox.UseSystemPasswordChar = $true
        $form.Controls.Add($keyBox)
        $hint = New-Object Windows.Forms.Label
        $hint.Text = 'Isi kedua kolom; bila sama, masukkan sandi yang sama.'
        $hint.Location = New-Object Drawing.Point(18,157)
        $hint.Size = New-Object Drawing.Size(490,25)
        $form.Controls.Add($hint)
        $ok = New-Object Windows.Forms.Button
        $ok.Text = 'Build production lokal'
        $ok.Location = New-Object Drawing.Point(200,197)
        $ok.Size = New-Object Drawing.Size(185,32)
        $ok.DialogResult = [Windows.Forms.DialogResult]::OK
        $form.Controls.Add($ok)
        $cancel = New-Object Windows.Forms.Button
        $cancel.Text = 'Batal'
        $cancel.Location = New-Object Drawing.Point(397,197)
        $cancel.Size = New-Object Drawing.Size(103,32)
        $cancel.DialogResult = [Windows.Forms.DialogResult]::Cancel
        $form.Controls.Add($cancel)
        $form.AcceptButton = $ok
        $form.CancelButton = $cancel
        if ($form.ShowDialog() -ne [Windows.Forms.DialogResult]::OK) { Set-BuildStatus 'CANCELLED' 'Owner closed local credential entry; no signing performed.'; return }
        if ([string]::IsNullOrEmpty($storeBox.Text) -or [string]::IsNullOrEmpty($keyBox.Text)) { Set-BuildStatus 'INPUT_REQUIRED' 'Both local concealed password fields are required.'; return }
        $env:KINETIC_UPLOAD_STORE_PASSWORD = $storeBox.Text
        $env:KINETIC_UPLOAD_KEY_PASSWORD = $keyBox.Text
        $storeBox.Clear(); $keyBox.Clear(); $form.Dispose(); $form = $null
    }
    Set-BuildStatus 'WAITING_FOR_DEMO_QA' 'Credentials stay transient; production build begins only after bounded DEMO QA finishes.'
    $qaGate = Join-Path $evidencePath 'app_open_final_ready.json'
    $qaDeadline = [DateTime]::UtcNow.AddMinutes(20)
    while (!(Test-Path -LiteralPath $qaGate)) {
        if ([DateTime]::UtcNow -gt $qaDeadline) { Set-BuildStatus 'QA_GATE_TIMEOUT' 'No build performed; QA completion marker missing.'; return }
        Start-Sleep -Seconds 2
    }
    $env:KINETIC_UPLOAD_STORE = $keyPath
    $env:KINETIC_UPLOAD_ALIAS = 'pendulum_upload'
    $env:KINETIC_AD_UNIT_APP_OPEN = 'ca-app-pub-2977279147214946/4369668921'
    $env:KINETIC_AD_UNIT_NATIVE = 'ca-app-pub-2977279147214946/9127171584'
    $env:KINETIC_AD_UNIT_INTERSTITIAL = 'ca-app-pub-2977279147214946/1142684447'
    $sourceFiles = @((Get-ChildItem -LiteralPath (Join-Path $projectPath 'app\src\main'),(Join-Path $projectPath 'music\src\main') -Recurse -File).FullName) + @((Join-Path $projectPath 'app\build.gradle.kts'))
    $sourceHashes = @{}
    foreach ($sourceFile in $sourceFiles) { $sourceHashes[$sourceFile] = (Get-FileHash -LiteralPath $sourceFile -Algorithm SHA256).Hash }
    Set-BuildStatus 'BUILD_RUNNING' 'Production bundle/APK, release JVM tests, music tests and release lint; no device or publishing tasks.'
    Push-Location -LiteralPath $projectPath
    try {
        # Redirect inside cmd so Windows PowerShell5 cannot turn compiler stderr into RemoteException.
        # No secret is interpolated into this command; signing uses inherited transient environment only.
        $gradleCommand = '.\gradlew.bat :app:verifyReleaseMode :app:bundleRelease :app:assembleRelease :app:testReleaseUnitTest :music:test :app:lintRelease -PkineticReleaseMode=production -PkineticAdmobAppId=ca-app-pub-2977279147214946~9380267110 -PkineticAdsAudience=GENERAL -PkineticUmpGeography=NONE -PkineticUmpTestDevices= --no-daemon --no-configuration-cache --console=plain > "D:\PROJECT\KINETIC_PENDULUM\handover\monetization_final\evidence_optional\production_build.log" 2>&1'
        & $env:ComSpec /d /c $gradleCommand
        $buildExit = $LASTEXITCODE
        if (Test-Path -LiteralPath $oldMetadataPath) { Copy-Item -LiteralPath $oldMetadataPath -Destination (Join-Path $evidencePath 'upload_key_verification.json') }
        if ($buildExit -ne 0) { Set-BuildStatus 'BUILD_FAILED' "Gradle exit $buildExit; see production_build.log (no password values)."; return }
        foreach ($sourceFile in $sourceFiles) {
            if (!(Test-Path -LiteralPath $sourceFile) -or (Get-FileHash -LiteralPath $sourceFile -Algorithm SHA256).Hash -cne $sourceHashes[$sourceFile]) {
                Set-BuildStatus 'SOURCE_CHANGED_REBUILD_REQUIRED' 'Production source changed during the build; no artifact copied as final.'; return
            }
        }
        Copy-Item -LiteralPath 'app\build\outputs\bundle\release\app-release.aab' -Destination (Join-Path $deliveryPath 'Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.aab')
        Copy-Item -LiteralPath 'app\build\outputs\apk\release\app-release.apk' -Destination (Join-Path $deliveryPath 'Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_STATIC_ONLY.apk')
        Set-BuildStatus 'BUILD_SUCCEEDED' 'New production AAB/APK copied. Static artifact inspection still required. No install/launch/upload performed.'
    } finally { Pop-Location }
} catch {
    Set-BuildStatus 'HELPER_FAILED' ('Local secure helper failed: ' + $_.Exception.GetType().Name + '. Inspect locally; no secrets included.')
} finally {
    foreach ($name in $names) { Remove-Item -LiteralPath "Env:$name" -ErrorAction SilentlyContinue }
    if ($null -ne $storeBox) { $storeBox.Clear() }
    if ($null -ne $keyBox) { $keyBox.Clear() }
    if ($null -ne $form) { $form.Dispose() }
    # The baseline task has a historical fixed output path. Preserve its exact prior bytes.
    if ($null -ne $oldMetadata) { [IO.File]::WriteAllBytes($oldMetadataPath, $oldMetadata) }
}
