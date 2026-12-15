<#
.SYNOPSIS
    Build, package, and code-sign the standalone ContinuousMark Windows installer (.exe).
#>
param(
    [string]$Version = "",
    [string]$CertThumbprint = "",
    [string]$PfxPath = "",
    [string]$PfxPassword = "",
    [switch]$SkipSigning
)

$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$DistDir = Join-Path $RootDir "dist"
$BuildDir = Join-Path $RootDir "build"
$ReleaseDir = Join-Path $RootDir "release"

Set-Location $RootDir

if (-not $Version) {
    $Version = (python -c "import version; print(version.APP_VERSION)").Trim()
}
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "Version '$Version' must look like 1.2.3" }
Write-Host "Building ContinuousMark $Version" -ForegroundColor Cyan

Write-Host "=== [1/5] Generating icon and Windows version metadata ===" -ForegroundColor Cyan
python packaging\generate_assets.py --version $Version
if ($LASTEXITCODE -ne 0) { throw "Asset generation failed." }

Write-Host "=== [2/5] Cleaning previous build/release directories ===" -ForegroundColor Cyan
if (Test-Path $DistDir) { Remove-Item -Recurse -Force $DistDir }
if (Test-Path $BuildDir) { Remove-Item -Recurse -Force $BuildDir }
if (Test-Path $ReleaseDir) { Remove-Item -Recurse -Force $ReleaseDir }
New-Item -ItemType Directory -Path $ReleaseDir | Out-Null

Write-Host "=== [3/5] Building standalone ContinuousMark.exe ===" -ForegroundColor Cyan
python -m PyInstaller --noconfirm --clean packaging\ContinuousMark.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }

$GuiExe = Join-Path $DistDir "ContinuousMark.exe"
if (-not (Test-Path $GuiExe)) {
    throw "Expected PyInstaller output ContinuousMark.exe was not produced."
}

# Resolve signing certificate
$SigningCert = $null
if (-not $SkipSigning) {
    if ($PfxPath -and (Test-Path $PfxPath)) {
        $secPwd = if ($PfxPassword) { ConvertTo-SecureString $PfxPassword -AsPlainText -Force } else { $null }
        $SigningCert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2
        if ($secPwd) {
            $SigningCert.Import($PfxPath, $secPwd, [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::Exportable)
        } else {
            $SigningCert.Import($PfxPath)
        }
    } elseif ($CertThumbprint) {
        $SigningCert = Get-ChildItem "Cert:\CurrentUser\My\$CertThumbprint" -ErrorAction SilentlyContinue
    } else {
        $SigningCert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
            Where-Object { $_.HasPrivateKey -and $_.NotAfter -gt (Get-Date) } |
            Sort-Object NotAfter -Descending |
            Select-Object -First 1
    }

    if (-not $SigningCert) {
        Write-Warning "No valid Code Signing certificate found. Continuing without Authenticode signature."
    } else {
        Write-Host "Using Code Signing Certificate: $($SigningCert.Subject) [$($SigningCert.Thumbprint)]" -ForegroundColor Green
    }
}

function Invoke-CodeSign {
    param([string]$FilePath)
    if (-not $SigningCert) { return }

    $timestampServers = @(
        "http://timestamp.digicert.com",
        "http://timestamp.sectigo.com"
    )
    $signed = $false
    foreach ($ts in $timestampServers) {
        $sig = Set-AuthenticodeSignature -FilePath $FilePath -Certificate $SigningCert -HashAlgorithm SHA256 -TimestampServer $ts -ErrorAction SilentlyContinue
        if ($sig -and $sig.SignerCertificate) {
            Write-Host "Signed (with timestamp $ts): $(Split-Path -Leaf $FilePath) -> $($sig.Status)" -ForegroundColor Green
            $signed = $true
            break
        }
    }
    if (-not $signed) {
        $sig = Set-AuthenticodeSignature -FilePath $FilePath -Certificate $SigningCert -HashAlgorithm SHA256
        if (-not $sig -or -not $sig.SignerCertificate) {
            throw "Failed to sign $FilePath"
        }
        Write-Host "Signed (no timestamp): $(Split-Path -Leaf $FilePath) -> $($sig.Status)" -ForegroundColor Yellow
    }
}

Write-Host "=== [4/5] Signing ContinuousMark.exe ===" -ForegroundColor Cyan
Invoke-CodeSign -FilePath $GuiExe

Write-Host "=== [5/5] Building and signing Windows Installer ===" -ForegroundColor Cyan
$IsccCandidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles}\Inno Setup 6\ISCC.exe",
    "${env:LOCALAPPDATA}\Programs\Inno Setup 6\ISCC.exe"
)
$IsccPath = $IsccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $IsccPath) {
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $IsccPath = $cmd.Source }
}
if (-not $IsccPath) {
    throw "Inno Setup compiler (ISCC.exe) not found."
}

& $IsccPath "/DMyAppVersion=$Version" "packaging\ContinuousMark.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup compilation failed." }

$SetupExe = Join-Path $ReleaseDir "ContinuousMark-Setup-$Version.exe"
Invoke-CodeSign -FilePath $SetupExe

Write-Host ""
Write-Host "Release build complete! Output in $ReleaseDir :" -ForegroundColor Green
Get-ChildItem -Path $ReleaseDir | Format-Table Name, Length
