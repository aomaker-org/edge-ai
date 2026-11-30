<#
.SYNOPSIS
    Casual, throttled, interruptible OneDrive file dehydrator (Free Up Space).
.DESCRIPTION
    Scans specified OneDrive folders and applies 'attrib +u -p' to unpin/dehydrate
    files that are currently physically taking disk space.
    Paces execution smoothly (casual rate) to avoid triggering OS/disk freezes.
#>
param(
    [string[]]$Targets = @(
        "C:\Users\feker\OneDrive\Videos",
        "C:\Users\feker\OneDrive\010_captures",
        "C:\Users\feker\OneDrive\20201003_camera_roll_from_fred_home_laptop",
        "C:\Users\feker\OneDrive\2021_000_20211009_pix_gdrive_ugh",
        "C:\Users\feker\OneDrive\20180806_dropbox_camera_pix",
        "C:\Users\feker\OneDrive\20180110_MC_rpi3b",
        "C:\Users\feker\OneDrive\260905-fred-breaking-jason-lab-vid"
    ),
    [int]$BatchSleepMs = 250,
    [int]$BatchSize = 10
)

$stopFile = "$PSScriptRoot\dehydrate_stop.signal"
if (Test-Path $stopFile) { Remove-Item $stopFile -Force }

Write-Output "=== Starting Casual OneDrive Dehydration ==="
Write-Output "To gracefully stop at any time: create file '$stopFile' or send Ctrl+C / kill."

$totalFilesDehydrated = 0
$totalBytesFreed = 0

foreach ($folder in $Targets) {
    if (-not (Test-Path $folder)) {
        Write-Output "Skipping missing target: $folder"
        continue
    }

    Write-Output "`nProcessing folder: $folder"
    $files = Get-ChildItem -Path $folder -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object { ($_.Attributes -band [IO.FileAttributes]::Offline) -eq 0 }

    $count = ($files | Measure-Object).Count
    Write-Output "Found $count cached files to dehydrate."

    $batchCount = 0
    foreach ($file in $files) {
        if (Test-Path $stopFile) {
            Write-Output "Stop signal detected. Exiting gracefully."
            break
        }

        try {
            $bytes = $file.Length
            # Dehydrate: +u (unpin), -p (clear pinned)
            attrib.exe +u -p "$($file.FullName)"
            $totalFilesDehydrated++
            $totalBytesFreed += $bytes
            $batchCount++

            if ($batchCount -ge $BatchSize) {
                $batchCount = 0
                $gbFreed = [math]::Round($totalBytesFreed / 1GB, 2)
                Write-Output "Progress: $totalFilesDehydrated files dehydrated (~$gbFreed GB freed on disk so far)..."
                Start-Sleep -Milliseconds $BatchSleepMs
            }
        }
        catch {
            Write-Error "Error dehydrating $($file.FullName): $_"
        }
    }

    if (Test-Path $stopFile) { break }
}

$finalGB = [math]::Round($totalBytesFreed / 1GB, 2)
Write-Output "`n=== Dehydration Run Complete ==="
Write-Output "Total files dehydrated: $totalFilesDehydrated"
Write-Output "Total disk space recovered: ~$finalGB GB"
