#requires -Version 7.0
<#
.SYNOPSIS
    Antigravity CLI statusline script for PowerShell 7.
.DESCRIPTION
    Reads AGY JSON input from stdin and renders a compact colored statusline
    mirroring the WSL2 statusline format:
    ctx:<tokens>k | gem5h:<quota>% | <model> [<mode>] | <branch> *<dirty>
#>

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$rawInput = [Console]::In.ReadToEnd()

if ([string]::IsNullOrWhiteSpace($rawInput)) {
    Write-Output "ctx:0k | gem5h:? | unknown [] | no-git"
    exit 0
}

try {
    $data = $rawInput | ConvertFrom-Json
} catch {
    Write-Output "ctx:0k | gem5h:? | parse-error [] | no-git"
    exit 0
}

# 1. Model & Mode
$model = if ($data.model.display_name) { $data.model.display_name } elseif ($data.model.id) { $data.model.id } else { "unknown" }
$mode = if ($data.cycle_mode) { $data.cycle_mode } else { "" }

# 2. Context Tokens
$curTok = 0
if ($data.context_window -and $data.context_window.current_usage) {
    $inp = [int64]($data.context_window.current_usage.input_tokens ?? 0)
    $cache = [int64]($data.context_window.current_usage.cache_read_input_tokens ?? 0)
    $curTok = $inp + $cache
}
if ($curTok -eq 0 -and $data.context_window) {
    $curTok = [int64]($data.context_window.total_input_tokens ?? 0)
}
$kTok = [math]::Floor($curTok / 1000)

if ($curTok -ge 50000) {
    $ctxStr = "$([char]27)[1;31mctx:${kTok}k [CLEAR!]$([char]27)[0m"
} elseif ($curTok -ge 35000) {
    $ctxStr = "$([char]27)[1;33mctx:${kTok}k [wrap-up]$([char]27)[0m"
} else {
    $ctxStr = "$([char]27)[0;32mctx:${kTok}k$([char]27)[0m"
}

# 3. Quota
$qLabel = "gem5h"
$qFrac = 1.0
if ($data.quota) {
    if ($model -match "gemini") {
        if ($data.quota.'gemini-5h') {
            $qFrac = [double]($data.quota.'gemini-5h'.remaining_fraction ?? 1.0)
        }
    } else {
        $qLabel = "3p5h"
        if ($data.quota.'3p-5h') {
            $qFrac = [double]($data.quota.'3p-5h'.remaining_fraction ?? 1.0)
        }
    }
}
$qPct = [math]::Round($qFrac * 100)

if ($qPct -le 20) {
    $qStr = "$([char]27)[1;31m${qLabel}:${qPct}%$([char]27)[0m"
} elseif ($qPct -le 50) {
    $qStr = "$([char]27)[0;33m${qLabel}:${qPct}%$([char]27)[0m"
} else {
    $qStr = "$([char]27)[0;32m${qLabel}:${qPct}%$([char]27)[0m"
}

# 4. Git Status
$cwd = if ($data.workspace -and $data.workspace.current_dir) { $data.workspace.current_dir } elseif ($data.cwd) { $data.cwd } else { (Get-Location).Path }
$gitStr = "no-git"

if (Test-Path $cwd) {
    $isGit = git -C $cwd rev-parse --is-inside-work-tree 2>&1
    if ($LASTEXITCODE -eq 0 -and $isGit -eq "true") {
        $branch = git -C $cwd rev-parse --abbrev-ref HEAD 2>&1
        if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($branch)) {
            $branch = git -C $cwd rev-parse --short HEAD 2>&1
        }
        $dirtyCount = (git -C $cwd status --porcelain 2>&1 | Measure-Object).Count
        $gitStr = "$branch"
        if ($dirtyCount -gt 0) {
            $gitStr = "$branch *${dirtyCount}"
        }
    }
}

Write-Output "${ctxStr} | ${qStr} | ${model} [${mode}] | ${gitStr}"
