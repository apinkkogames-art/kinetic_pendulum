param([switch]$SkipBuild)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$keyPath = 'D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks'
$keyAlias = 'kinetic_arkhdev_upload'
$certificatePath = 'D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload_cert.pem'
$evidence = Join-Path $root 'handover\identity_migration_final\evidence_optional'
$javaBin = Join-Path $env:JAVA_HOME 'bin'
$keytool = Join-Path $javaBin 'keytool.exe'
if (-not (Test-Path -LiteralPath $keytool)) { throw 'JAVA_HOME must point to the pinned local JDK 17.' }
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
Write-Host 'Kinetic Music: Pendulum - OWNER CONTROLLED LOCAL UPLOAD KEY' -ForegroundColor Cyan
Write-Host 'The earlier automatic migration key is NOT the final upload key.'
Write-Host "Target: $keyPath | alias: $keyAlias | RSA4096 / JKS / 10000 days / CN=Arkh Dev / O=Arkh Dev"
Write-Host 'No Google Play registration, upload or account action will run.'
Write-Host 'Passwords are entered only here, hidden, and are not saved by this script. Record them in your own password manager.'
$exists = Test-Path -LiteralPath $keyPath
if ($exists) {
    Write-Host 'A key already exists at the owner target path. It will only be validated, never overwritten.' -ForegroundColor Yellow
    $Host.UI.RawUI.WindowTitle = 'Kinetic - validasi password key owner yang sama'
} else {
    $approval = Read-Host 'Approve creating the replacement key at the target path? Type BUAT ULANG'
    if ($approval -cne 'BUAT ULANG') { Write-Host 'Canceled without creating a key.'; exit 0 }
}
function Read-ConfirmedSecret([string]$label) {
    $secure1 = Read-Host $label -AsSecureString
    $secure2 = Read-Host "$label (repeat)" -AsSecureString
    $b1 = [IntPtr]::Zero; $b2 = [IntPtr]::Zero
    try {
        $b1 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure1)
        $b2 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure2)
        $s1 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b1)
        $s2 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b2)
        if ($s1 -cne $s2) { throw 'Password confirmation did not match. Nothing is logged.' }
        return $secure1
    } finally {
        $s1 = $null; $s2 = $null
        if ($b1 -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b1) }
        if ($b2 -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b2) }
        $secure2.Dispose()
    }
}
function To-TransientString([Security.SecureString]$secret) {
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    try { return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
}
$storeSecret = $null; $keySecret = $null
try {
    $storeSecret = Read-ConfirmedSecret 'Keystore password (hidden)'
    $keySecret = Read-ConfirmedSecret 'Key password (hidden)'
    if (-not $exists) {
        $saved = Read-Host 'Confirm both passwords are saved in your own password manager. Type TERSIMPAN'
        if ($saved -cne 'TERSIMPAN') { throw 'Owner password storage not confirmed. No key creation or signing performed.' }
    }
    $env:KINETIC_UPLOAD_STORE_PASSWORD = To-TransientString $storeSecret
    $env:KINETIC_UPLOAD_KEY_PASSWORD = To-TransientString $keySecret
    $env:KINETIC_UPLOAD_STORE = $keyPath
    $env:KINETIC_UPLOAD_ALIAS = $keyAlias
    if (-not $exists) {
        New-Item -ItemType Directory -Path (Split-Path -Parent $keyPath) -Force | Out-Null
        & $keytool -genkeypair -keystore $keyPath -alias $keyAlias -storetype JKS -keyalg RSA -keysize 4096 -validity 10000 -dname 'CN=Arkh Dev, O=Arkh Dev, C=ID' -storepass:env KINETIC_UPLOAD_STORE_PASSWORD -keypass:env KINETIC_UPLOAD_KEY_PASSWORD -noprompt
        if ($LASTEXITCODE -ne 0) { throw 'keytool creation failed; no final signing performed.' }
    }
    & $keytool -exportcert -rfc -keystore $keyPath -alias $keyAlias -storepass:env KINETIC_UPLOAD_STORE_PASSWORD -file $certificatePath
    if ($LASTEXITCODE -ne 0) { throw 'Key alias/password validation failed; existing key left untouched.' }
    $certificate = New-Object Security.Cryptography.X509Certificates.X509Certificate2($certificatePath)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $fingerprint = ([BitConverter]::ToString($sha.ComputeHash($certificate.RawData))).Replace('-', ':') }
    finally { $sha.Dispose() }
    $result = [ordered]@{ path=$keyPath; alias=$keyAlias; certificate_sha256=$fingerprint; owner_entered_credentials=$true; automatic_password=$false; existing_key_validated=$exists; play_upload_authorized=$false; build_status='NOT_RUN'; encrypted_backup_status='OWNER_ACTION_PENDING' }
    $receipt = Join-Path $evidence 'owner_credential_control_receipt.json'
    $result | ConvertTo-Json | Set-Content -LiteralPath $receipt -Encoding UTF8
    Write-Host "Certificate SHA-256: $fingerprint"
    if (-not $SkipBuild) {
        Write-Host 'Validating key metadata and building local release APK/AAB. No upload tasks are enabled.' -ForegroundColor Cyan
        $stdout = Join-Path $evidence 'owner_interactive_release_build.log'
        $stderr = Join-Path $evidence 'owner_interactive_release_build_stderr.log'
        $process = Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -WorkingDirectory $root -ArgumentList @('/d','/c','gradlew.bat --no-daemon --console=plain :app:verifyUploadKeyMetadata assembleRelease bundleRelease lintRelease') -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -Wait -PassThru
        $result.build_status = if ($process.ExitCode -eq 0) { 'BUILD_SUCCESSFUL' } else { 'BUILD_FAILED' }
        $result | ConvertTo-Json | Set-Content -LiteralPath $receipt -Encoding UTF8
        if ($process.ExitCode -ne 0) { throw "Local build failed. Inspect $stdout and $stderr; key was not uploaded." }
        Write-Host 'Local release build completed. Artifacts still require Codex inspection and are NOT FOR PLAY UPLOAD.' -ForegroundColor Green
    }
    Write-Host 'Back up the JKS in two owner-controlled encrypted offline locations. Store both passwords separately in your password manager; record the certificate fingerprint.'
} finally {
    Remove-Item Env:KINETIC_UPLOAD_STORE_PASSWORD,Env:KINETIC_UPLOAD_KEY_PASSWORD,Env:KINETIC_UPLOAD_STORE,Env:KINETIC_UPLOAD_ALIAS -ErrorAction SilentlyContinue
    if ($storeSecret) { $storeSecret.Dispose() }
    if ($keySecret) { $keySecret.Dispose() }
}
