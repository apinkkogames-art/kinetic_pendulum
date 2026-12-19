param([switch]$UseExistingEnvironment)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$evidence = Join-Path $root 'handover\arkhdev_r6_fast_ads\evidence_optional'
$key = 'D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks'
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$storeSecret = $null; $keySecret = $null
function To-TransientString([Security.SecureString]$secret) {
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
}
try {
    if (-not (Test-Path -LiteralPath $key)) { throw 'Existing key missing; key creation prohibited' }
    $Host.UI.RawUI.WindowTitle = 'R6 - existing Arkh Dev key - hidden password input'
    Write-Host 'R6: password key yang SUDAH ADA. Input tersembunyi; tidak disimpan/dicetak. Tidak ada upload.'
    if (-not $UseExistingEnvironment) {
        $storeSecret = Read-Host 'Keystore password (hidden)' -AsSecureString
        $keySecret = Read-Host 'Key password (hidden)' -AsSecureString
        $env:KINETIC_UPLOAD_STORE_PASSWORD = To-TransientString $storeSecret
        $env:KINETIC_UPLOAD_KEY_PASSWORD = To-TransientString $keySecret
    }
    if (-not $env:KINETIC_UPLOAD_STORE_PASSWORD -or -not $env:KINETIC_UPLOAD_KEY_PASSWORD) { throw 'Credentials unavailable' }
    $env:KINETIC_UPLOAD_STORE = $key
    $env:KINETIC_UPLOAD_ALIAS = 'kinetic_arkhdev_upload'
    @{status='CREDENTIALS_ENTERED_WAITING_SOURCE';key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $evidence 'signing_status.json')
    Write-Host 'Menunggu patch dan targeted QA selesai sebelum satu final release build...'
    $deadline = (Get-Date).AddHours(2)
    while (-not (Test-Path -LiteralPath (Join-Path $evidence 'SOURCE_READY'))) {
        if ((Get-Date) -gt $deadline) { throw 'Source readiness timeout' }
        Start-Sleep -Seconds 2
    }
    $command = 'gradlew.bat --no-daemon --console=plain :app:testReleaseUnitTest lintRelease assembleRelease bundleRelease -PkineticAdmobDemoOnly=false'
    $p = Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -WorkingDirectory $root -ArgumentList @('/d','/c',$command) -WindowStyle Hidden -RedirectStandardOutput (Join-Path $evidence 'final_release_build.log') -RedirectStandardError (Join-Path $evidence 'final_release_stderr.log') -Wait -PassThru
    @{command=$command;exit_code=$p.ExitCode} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $evidence 'final_release_command.json')
    if ($p.ExitCode -ne 0) { throw ('Final Gradle build failed: '+$p.ExitCode) }
    @{status='SIGNED_BUILD_SUCCESSFUL';key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $evidence 'signing_status.json')
    Write-Host 'Build selesai. Codex memverifikasi bundle dan fingerprint. Tidak ada upload.'
} catch {
    @{status='BLOCKED';reason=$_.Exception.Message;key_regenerated=$false} | ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $evidence 'signing_status.json')
    Write-Host $_.Exception.Message -ForegroundColor Red
} finally {
    Remove-Item Env:KINETIC_UPLOAD_STORE_PASSWORD,Env:KINETIC_UPLOAD_KEY_PASSWORD,Env:KINETIC_UPLOAD_STORE,Env:KINETIC_UPLOAD_ALIAS -ErrorAction SilentlyContinue
    if ($storeSecret) { $storeSecret.Dispose() }; if ($keySecret) { $keySecret.Dispose() }
}
