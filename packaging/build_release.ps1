<#
.SYNOPSIS
    Build, package, code-sign, and checksum ContinuousMark Windows release artifacts.
#>
param(
    [string]$Version = "1.0.0",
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

Write-Host "=== [1/6] Generating icon and Windows version metadata ===" -ForegroundColor Cyan
python packaging\generate_assets.py
if ($LASTEXITCODE -ne 0) { throw "Asset generation failed." }

Write-Host "=== [2/6] Cleaning previous build/release directories ===" -ForegroundColor Cyan
if (Test-Path $DistDir) { Remove-Item -Recurse -Force $DistDir }
if (Test-Path $BuildDir) { Remove-Item -Recurse -Force $BuildDir }
if (Test-Path $ReleaseDir) { Remove-Item -Recurse -Force $ReleaseDir }
New-Item -ItemType Directory -Path $ReleaseDir | Out-Null

Write-Host "=== [3/6] Building ContinuousMark.exe and continuousmark-cli.exe ===" -ForegroundColor Cyan
python -m PyInstaller --noconfirm --clean packaging\ContinuousMark.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller GUI build failed." }

python -m PyInstaller --noconfirm --clean packaging\ContinuousMarkCLI.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller CLI build failed." }

$GuiExe = Join-Path $DistDir "ContinuousMark.exe"
$CliExe = Join-Path $DistDir "continuousmark-cli.exe"
if (-not (Test-Path $GuiExe) -or -not (Test-Path $CliExe)) {
    throw "Expected PyInstaller outputs were not produced."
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

Write-Host "=== [4/6] Signing executables ===" -ForegroundColor Cyan
Invoke-CodeSign -FilePath $GuiExe
Invoke-CodeSign -FilePath $CliExe

Write-Host "=== [5/6] Building and signing Windows Installer ===" -ForegroundColor Cyan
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

Write-Host "=== [6/6] Packaging portable artifacts and SHA-256 checksums ===" -ForegroundColor Cyan
$PortableExe = Join-Path $ReleaseDir "ContinuousMark-Portable-$Version.exe"
Copy-Item $GuiExe $PortableExe -Force

$PortableStage = Join-Path $BuildDir "portable_stage"
New-Item -ItemType Directory -Path $PortableStage -Force | Out-Null
Copy-Item $GuiExe (Join-Path $PortableStage "ContinuousMark.exe")
Copy-Item $CliExe (Join-Path $PortableStage "continuousmark-cli.exe")
Copy-Item (Join-Path $RootDir "README.md") (Join-Path $PortableStage "README.md")
Copy-Item (Join-Path $RootDir "LICENSE") (Join-Path $PortableStage "LICENSE")

$PortableZip = Join-Path $ReleaseDir "ContinuousMark-Portable-$Version-win64.zip"
Compress-Archive -Path (Join-Path $PortableStage "*") -DestinationPath $PortableZip -Force

if ($SigningCert) {
    $PublicCer = Join-Path $ReleaseDir "ContinuousMark-Publisher-Public.cer"
    Export-Certificate -Cert $SigningCert -FilePath $PublicCer -Type CERT | Out-Null
}

# Generate SHA256SUMS.txt
$ChecksumLines = Get-ChildItem -Path $ReleaseDir -File | Sort-Object Name | ForEach-Object {
    $hash = (Get-FileHash -Path $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $($_.Name)"
}
$ChecksumFile = Join-Path $ReleaseDir "SHA256SUMS.txt"
$ChecksumLines | Out-File -FilePath $ChecksumFile -Encoding ascii

Write-Host ""
Write-Host "Release build complete! Artifacts in $ReleaseDir :" -ForegroundColor Green
Get-ChildItem -Path $ReleaseDir | Format-Table Name, Length
