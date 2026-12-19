param([switch]$UseExistingEnvironment,[switch]$Incremental,[string]$RunLabel='', [string]$ReadyFile='SOURCE_READY')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$evidence = Join-Path $root 'handover\arkhdev_r5\evidence_optional'
$key = 'D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks'
$expected = '03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9'
if (-not (Test-Path -LiteralPath $key)) { throw 'Existing owner key missing. Key creation is prohibited.' }
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$storeSecret = $null; $keySecret = $null
function To-TransientString([Security.SecureString]$secret) {
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
}
try {
    $Host.UI.RawUI.WindowTitle = 'FINAL R5 - password tersembunyi key Arkh Dev yang SUDAH ADA'
    Write-Host 'FINAL R5: gunakan password keystore Arkh Dev yang sudah ada. Tidak membuat key baru.' -ForegroundColor Cyan
    Write-Host 'Password hanya sementara di proses ini; tidak disimpan atau dicetak. Tidak ada upload Google Play.'
    if (-not $UseExistingEnvironment) {
        $storeSecret = Read-Host 'Keystore password (hidden)' -AsSecureString
        $keySecret = Read-Host 'Key password (hidden)' -AsSecureString
        $env:KINETIC_UPLOAD_STORE_PASSWORD = To-TransientString $storeSecret
        $env:KINETIC_UPLOAD_KEY_PASSWORD = To-TransientString $keySecret
    }
    if (-not $env:KINETIC_UPLOAD_STORE_PASSWORD -or -not $env:KINETIC_UPLOAD_KEY_PASSWORD) { throw 'Owner credentials unavailable' }
    $env:KINETIC_UPLOAD_STORE = $key
    $env:KINETIC_UPLOAD_ALIAS = 'kinetic_arkhdev_upload'
    $cert = New-Object Security.Cryptography.X509Certificates.X509Certificate2('D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload_cert.pem')
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $actual = ([BitConverter]::ToString($sha.ComputeHash($cert.RawData))).Replace('-', ':') }
    finally { $sha.Dispose() }
    if ($actual -cne $expected) { throw 'Public certificate fingerprint mismatch' }
    $statusFile = Join-Path $evidence ($RunLabel + 'signing_status.json')
    @{status='CREDENTIALS_ENTERED_WAITING_SOURCE'; expected_fingerprint=$expected; key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath $statusFile
    Write-Host 'Menunggu Codex menyelesaikan perubahan source sebelum build...' -ForegroundColor Yellow
    $deadline = (Get-Date).AddHours(2)
    while (-not (Test-Path -LiteralPath (Join-Path $evidence $ReadyFile))) {
        if ((Get-Date) -gt $deadline) { throw 'Source readiness timeout; no signing performed' }
        Start-Sleep -Seconds 2
    }
    $commands = @()
    if (-not $Incremental) { $commands += '--no-daemon --console=plain clean' }
    $commands += '--no-daemon --console=plain :music:test testDebugUnitTest :app:testReleaseUnitTest lintDebug lintRelease assembleDebug assembleDebugAndroidTest assembleRelease bundleRelease -PkineticAdmobDemoOnly=false'
    $results = @()
    for ($i=0; $i -lt $commands.Count; $i++) {
        $log = Join-Path $evidence ($RunLabel + 'signed_build_' + $i + '.log')
        $err = Join-Path $evidence ($RunLabel + 'signed_build_' + $i + '_stderr.log')
        $p = Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -WorkingDirectory $root -ArgumentList @('/d','/c',('gradlew.bat ' + $commands[$i])) -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError $err -Wait -PassThru
        $results += @{command=('gradlew.bat ' + $commands[$i]);exit_code=$p.ExitCode;log=$log;stderr=$err}
        $results | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $evidence ($RunLabel + 'signed_commands.json')) -Encoding UTF8
        if ($p.ExitCode -ne 0) { throw ('Gradle failed, exit ' + $p.ExitCode + '. See ' + $log) }
    }
    @{status='SIGNED_BUILD_SUCCESSFUL';expected_fingerprint=$expected;key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath $statusFile
    Write-Host 'Build release selesai. Codex akan memvalidasi signature dan bundle. Tidak ada upload.' -ForegroundColor Green
} catch {
    @{status='BLOCKED';reason=$_.Exception.Message;key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $evidence ($RunLabel + 'signing_status.json'))
    Write-Host $_.Exception.Message -ForegroundColor Red
} finally {
    Remove-Item Env:KINETIC_UPLOAD_STORE_PASSWORD,Env:KINETIC_UPLOAD_KEY_PASSWORD,Env:KINETIC_UPLOAD_STORE,Env:KINETIC_UPLOAD_ALIAS -ErrorAction SilentlyContinue
    if ($storeSecret) { $storeSecret.Dispose() }; if ($keySecret) { $keySecret.Dispose() }
}
