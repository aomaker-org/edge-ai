Here is a clean, interactive PowerShell 7 script (`Manage-Models.ps1`) that gives you a menu to list, download specific quantizations, and delete models from `C:\AI_models`.

Save the code below as **`Manage-Models.ps1`** and run it using `pwsh Manage-Models.ps1`.

```powershell
# Requires PowerShell 7+
# Manage-Models.ps1 - Interactive model manager for Hugging Face CLI

$BaseDir = "C:\AI_models"

# Ensure base directory exists
if (-not (Test-Path $BaseDir)) {
    New-Item -ItemType Directory -Path $BaseDir -Force | Out-Null
}

# Update active session environment variable if needed
$env:HF_HOME = $BaseDir

# Model catalogue definitions
$Models = @{
    "1" = @{
        Name        = "TinyLlama 1.1B Chat (GGUF)"
        Repo        = "TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF"
        SubFolder   = "TinyLlama-1.1B-Chat-v1.0-GGUF"
        IsGGUF      = $true
        Quants      = @("Q4_K_M", "Q5_K_M", "Q8_0", "Q2_K")
    }
    "2" = @{
        Name        = "Gemma 3n E2B IT LiteRT"
        Repo        = "google/gemma-3n-E2B-it-litert-lm"
        SubFolder   = "gemma-3n-E2B-it-litert-lm"
        IsGGUF      = $false
        Quants      = @()
    }
}

function Show-Header {
    Clear-Host
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "    AI Model Manager (C:\AI_models)     " -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host ""
}

function List-InstalledModels {
    Show-Header
    Write-Host "--- Installed Models / Quantizations ---" -ForegroundColor Yellow
    
    $Files = Get-ChildItem -Path $BaseDir -Recurse -File -ErrorAction SilentlyContinue | 
             Where-Object { $_.Extension -in ".gguf", ".bin", ".task", ".tflite", ".json" }

    if (-not $Files) {
        Write-Host "No model files found in $BaseDir." -ForegroundColor DarkGray
    } else {
        foreach ($file in $Files) {
            $relPath = $file.FullName.Replace("$BaseDir\", "")
            $sizeMB = [math]::Round($file.Length / 1MB, 2)
            Write-Host " • [$sizeMB MB] " -ForegroundColor Green -NoNewline
            Write-Host $relPath
        }
    }
    Write-Host ""
}

function Download-ModelMenu {
    Show-Header
    Write-Host "--- Download Model ---" -ForegroundColor Yellow
    Write-Host "1) TinyLlama 1.1B Chat (GGUF)"
    Write-Host "2) Gemma 3n E2B IT LiteRT"
    Write-Host "B) Back to Main Menu"
    Write-Host ""
    
    $choice = Read-Host "Select model to download"
    
    if ($Models.ContainsKey($choice)) {
        $selected = $Models[$choice]
        $targetDir = Join-Path $BaseDir $selected.SubFolder

        if ($selected.IsGGUF) {
            Show-Header
            Write-Host "Select Quantization for $($selected.Name):" -ForegroundColor Yellow
            for ($i = 0; $i -lt $selected.Quants.Count; $i++) {
                Write-Host "$($i + 1)) *$($selected.Quants[$i])*.gguf"
            }
            Write-Host "A) Download ALL Quantizations (Warning: Large)"
            
            $qChoice = Read-Host "`nChoice"
            
            if ($qChoice -match '^\d+$' -and [int]$qChoice -le $selected.Quants.Count -and [int]$qChoice -gt 0) {
                $quant = $selected.Quants[[int]$qChoice - 1]
                Write-Host "`nDownloading $quant pattern to $targetDir..." -ForegroundColor Cyan
                huggingface-cli download $selected.Repo --include "*.$quant.gguf" --local-dir $targetDir
            }
            elseif ($qChoice -eq 'A' -or $qChoice -eq 'a') {
                Write-Host "`nDownloading ALL files to $targetDir..." -ForegroundColor Cyan
                huggingface-cli download $selected.Repo --local-dir $targetDir
            }
        } else {
            Write-Host "`nDownloading full repo to $targetDir..." -ForegroundColor Cyan
            huggingface-cli download $selected.Repo --local-dir $targetDir
        }
        
        Write-Host "`nDone!" -ForegroundColor Green
        Pause
    }
}

function Remove-ModelMenu {
    Show-Header
    Write-Host "--- Remove Installed Model / Quantization ---" -ForegroundColor Red
    
    $items = Get-ChildItem -Path $BaseDir -Recurse | Where-Object { $_.PSIsContainer -or $_.Extension -eq ".gguf" }

    if (-not $items) {
        Write-Host "Nothing found to remove." -ForegroundColor DarkGray
        Pause
        return
    }

    for ($i = 0; $i -lt $items.Count; $i++) {
        $item = $items[$i]
        $label = if ($item.PSIsContainer) { "[DIR]  " } else { "[FILE] " }
        $relPath = $item.FullName.Replace("$BaseDir\", "")
        Write-Host "$($i + 1)) $label $relPath"
    }
    Write-Host "B) Back to Main Menu"
    
    $choice = Read-Host "`nSelect item number to DELETE"
    
    if ($choice -match '^\d+$' -and [int]$choice -le $items.Count -and [int]$choice -gt 0) {
        $target = $items[[int]$choice - 1]
        $confirm = Read-Host "Are you sure you want to delete '$($target.Name)'? (y/N)"
        if ($confirm -eq 'y' -or $confirm -eq 'Y') {
            Remove-Item -Path $target.FullName -Recurse -Force
            Write-Host "Removed successfully." -ForegroundColor Green
            Pause
        }
    }
}

# Main Application Loop
do {
    List-InstalledModels
    Write-Host "--- Menu Options ---" -ForegroundColor Cyan
    Write-Host "1) Download a Model / Quantization"
    Write-Host "2) Remove a Downloaded Model / Quantization"
    Write-Host "Q) Quit"
    Write-Host ""
    
    $input = Read-Host "Choose an option"
    
    switch ($input.ToUpper()) {
        "1" { Download-ModelMenu }
        "2" { Remove-ModelMenu }
        "Q" { Write-Host "`nExiting. Goodbye!"; break }
    }
} while ($input.ToUpper() -ne "Q")

```

### Key Script Features

* **No Profile Dependencies:** Standard native PS7 execution using hashtables and `switch` statements.
* **Selective Quantization:** Automates adding `--include "*.<QUANT>.gguf"` so you don't pull unnecessary files unless explicitly requested.
* **Local Inventory Tracking:** Scans `C:\AI_models` on every loop so you instantly see what files are taking up disk space and their size in MB.
* **Safe Cleanups:** Allows targeted file or directory removal without having to manually hunt through Windows File Explorer.