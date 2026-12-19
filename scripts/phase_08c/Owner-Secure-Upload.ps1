# Run only in the owner's LOCAL interactive PowerShell. Never paste secrets into chat.
[CmdletBinding()]
param([switch]$BuildSignedQa)
$ErrorActionPreference = 'Stop'
$projectPath = 'D:\PROJECT\KINETIC_PENDULUM'
$keyDirectory = 'D:\SECURE_ANDROID_KEYS\KINETIC_PENDULUM'
$keyPath = Join-Path $keyDirectory 'kinetic_pendulum_upload.jks'
$certPath = Join-Path $keyDirectory 'kinetic_pendulum_upload_cert.pem'
$keytoolPath = Join-Path $env:JAVA_HOME 'bin\keytool.exe'
if (!(Test-Path -LiteralPath $keytoolPath)) { throw 'JDK17+ JAVA_HOME/keytool is required.' }
if ([Console]::IsInputRedirected) { throw 'Use an interactive owner terminal, never redirected input.' }
if (!(Test-Path -LiteralPath $keyDirectory)) {
    New-Item -ItemType Directory -Path $keyDirectory | Out-Null
    $ownerSid = [Security.Principal.WindowsIdentity]::GetCurrent().User
    $acl = New-Object Security.AccessControl.DirectorySecurity
    $acl.SetOwner($ownerSid)
    $acl.SetAccessRuleProtection($true, $false)
    $rule = New-Object Security.AccessControl.FileSystemAccessRule($ownerSid, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
    Set-Acl -LiteralPath $keyDirectory -AclObject $acl
}
Write-Host 'UPLOAD key only. If this app already has a Play upload certificate, stop and compare it first.'
if (!(Test-Path -LiteralPath $keyPath)) {
    Write-Host 'Choose a UNIQUE password of at least 20 random characters; save it in your offline password manager.'
    Write-Host 'Enter passwords ONLY at the concealed keytool prompts below. No transcript or screen recording.'
    & $keytoolPath -genkeypair -v -keystore $keyPath -storetype JKS -alias pendulum_upload -keyalg RSA -keysize 4096 -validity 10000 -dname 'CN=PalapaDevStudio, OU=Android, O=PalapaDevStudio, C=ID'
    if ($LASTEXITCODE -ne 0) { throw 'Key creation did not complete. Existing file will never be overwritten.' }
} else {
    Write-Host 'Existing JKS found; it will be inspected, NEVER replaced or rotated.'
}
if (!$BuildSignedQa) {
    & $keytoolPath -list -v -keystore $keyPath -storetype JKS
    if ($LASTEXITCODE -ne 0) { throw 'JKS verification failed.' }
}
if (!(Test-Path -LiteralPath $certPath)) {
    & $keytoolPath -exportcert -rfc -keystore $keyPath -alias pendulum_upload -file $certPath
    if ($LASTEXITCODE -ne 0) { throw 'Public certificate export failed.' }
}
& $keytoolPath -printcert -file $certPath
if ($LASTEXITCODE -ne 0) { throw 'Certificate inspection failed.' }
Write-Host 'Verify exactly ONE PrivateKeyEntry, alias pendulum_upload, RSA4096 and validity; keep TWO secure offline backups.'
if (!$BuildSignedQa) { return }
$storeSecure = Read-Host 'JKS store password (concealed)' -AsSecureString
$keySecure = Read-Host 'JKS key password (concealed; enter store password again if identical)' -AsSecureString
$storePointer = [IntPtr]::Zero
$keyPointer = [IntPtr]::Zero
try {
    $storePointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($storeSecure)
    $keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($keySecure)
    $env:KINETIC_UPLOAD_STORE = $keyPath
    $env:KINETIC_UPLOAD_ALIAS = 'pendulum_upload'
    $env:KINETIC_UPLOAD_STORE_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($storePointer)
    $env:KINETIC_UPLOAD_KEY_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)
    Push-Location -LiteralPath $projectPath
    try {
        & .\gradlew.bat :app:deliverSignedQaArtifacts -PkineticReleaseMode=qa --no-daemon --no-configuration-cache --console=plain
        if ($LASTEXITCODE -ne 0) { throw 'Signed QA build failed.' }
        Write-Host 'DEMO / NOT_UPLOAD artifacts in app\build\outputs. This does NOT authorize Play upload.'
    } finally { Pop-Location }
} finally {
    @('KINETIC_UPLOAD_STORE','KINETIC_UPLOAD_ALIAS','KINETIC_UPLOAD_STORE_PASSWORD','KINETIC_UPLOAD_KEY_PASSWORD') | ForEach-Object { Remove-Item -LiteralPath "Env:$_" -ErrorAction SilentlyContinue }
    if ($storePointer -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($storePointer) }
    if ($keyPointer -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer) }
    $storeSecure.Dispose(); $keySecure.Dispose()
}
