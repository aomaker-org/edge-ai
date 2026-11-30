# ==============================================================================
# Script:      backup_and_offload_distro.ps1
# Purpose:     Shut down, export target WSL distro to compressed tar, and offload
# Target:      Windows 11 / PowerShell 7 (pwsh)
# Version:     260826-v1
# Attribution: fekerr & Gemini (2026-08-26 Offload Protocol)
# ==============================================================================

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$DistroName = "Ubuntu-24.04",

    [Parameter(Mandatory = $false)]
    [string]$ExportDir = "C:\WSL_Backups",

    [Parameter(Mandatory = $false)]
    [string]$RcloneRemote = "gdrive:wsl_backups"
)

$Timestamp = (Get-Date).ToString("yyyyMMdd_HHmm")
$TarFile = Join-Path $ExportDir "${DistroName}_${Timestamp}.tar.gz"

if (-not (Test-Path $ExportDir)) {
    New-Item -ItemType Directory -Path $ExportDir -Force | Out-Null
}

Write-Host "`n[*] Target Distro: $DistroName" -ForegroundColor Cyan
Write-Host "[*] Export Path:   $TarFile" -ForegroundColor Cyan

# 1. Gracefully shut down running WSL instances
Write-Host "`n[*] Terminating active WSL sessions to ensure filesystem consistency..." -ForegroundColor Cyan
wsl.exe --shutdown
Start-Sleep -Seconds 2

# 2. Export and compress with tar (streaming without huge intermediate uncompressed file)
Write-Host "[*] Exporting and compressing filesystem (this may take a few minutes)..." -ForegroundColor Cyan
$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

# wsl --export outputs a raw tar stream, pipe to tar/gzip
wsl.exe --export $DistroName - | tar.exe -czf $TarFile -

$Stopwatch.Stop()
$ElapsedSec = [math]::Round($Stopwatch.Elapsed.TotalSeconds, 1)

if (-not (Test-Path $TarFile)) {
    Write-Error "[!] Export failed. Destination archive was not created: $TarFile"
    exit 1
}

$ArchiveSize = (Get-Item $TarFile).Length / 1GB
Write-Host ("`n[+] Export completed in {0}s! Compressed Size: {1:N2} GB" -f $ElapsedSec, $ArchiveSize) -ForegroundColor Green

# 3. Compute SHA256 integrity hash
Write-Host "[*] Calculating SHA256 checksum..." -ForegroundColor Cyan
$Hash = (Get-FileHash -Path $TarFile -Algorithm SHA256).Hash
Write-Host "[+] SHA256: $Hash" -ForegroundColor Yellow

$ManifestFile = Join-Path $ExportDir "${DistroName}_${Timestamp}.cas.json"
$Manifest = [PSCustomObject]@{
    DistroName    = $DistroName
    Timestamp     = (Get-Date).ToString("o")
    ArchiveFile   = (Get-Item $TarFile).Name
    SizeBytes     = (Get-Item $TarFile).Length
    SizeGB        = [math]::Round($ArchiveSize, 2)
    Sha256        = $Hash
    RcloneTarget  = "$RcloneRemote/" + (Get-Item $TarFile).Name
}
$Manifest | ConvertTo-Json -Depth 3 | Set-Content -Path $ManifestFile -Encoding utf8
Write-Host "[+] Pointer metadata written -> $ManifestFile" -ForegroundColor Green

# 4. Offload via rclone (if rclone is configured)
if (Get-Command "rclone" -ErrorAction SilentlyContinue) {
    Write-Host "`n[*] Pushing archive and pointer to remote ($RcloneRemote)..." -ForegroundColor Cyan
    rclone copy $TarFile $RcloneRemote --progress
    rclone copy $ManifestFile $RcloneRemote --progress
    Write-Host "[+] Remote offload complete!" -ForegroundColor Green
} else {
    Write-Warning "[!] 'rclone' executable not found in PATH. Archive is safely stored locally at: $TarFile"
}

Write-Host ("`n" + ("=" * 78))
Write-Host "Next Step to Reclaim Host Space (Once archive is verified):" -ForegroundColor Cyan
Write-Host "  wsl.exe --unregister $DistroName" -ForegroundColor Yellow
Write-Host ("=" * 78) + "`n"

# end of file: backup_and_offload_distro.ps1
