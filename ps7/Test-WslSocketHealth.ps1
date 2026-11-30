<#
.SYNOPSIS
    Diagnoses host TCP socket health, dynamic port availability, and WSL service status.

.DESCRIPTION
    Checks for conditions associated with Wsl/Service/WSAENOBUFS (Windows Sockets Error 10055),
    including dynamic port exhaustion, excessive TIME_WAIT connections, and WslService health.

.EXAMPLE
    pwsh -File .\ps7\Test-WslSocketHealth.ps1
#>

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "=== WSL Socket & Ephemeral Port Diagnostic ===" -ForegroundColor Cyan

# 1. Check WSL Service
Write-Host "`n[*] Checking WslService status..." -ForegroundColor Yellow
try {
    $wslService = Get-Service -Name "WslService" -ErrorAction SilentlyContinue
    if ($null -ne $wslService) {
        Write-Host "    WslService Status: $($wslService.Status)" -ForegroundColor Green
    } else {
        Write-Host "    WslService not found as standard service." -ForegroundColor DarkGray
    }
} catch {
    Write-Host "    Failed to query WslService: $_" -ForegroundColor Red
}

# 2. Check Dynamic Port Ranges
Write-Host "`n[*] Querying IPv4 Dynamic Port Range..." -ForegroundColor Yellow
try {
    $portInfo = netsh int ipv4 show dynamicport tcp
    $portInfo | ForEach-Object { Write-Host "    $_" }
} catch {
    Write-Host "    Error querying dynamic port range: $_" -ForegroundColor Red
}

# 3. Connection Summary by State
Write-Host "`n[*] Summarizing TCP Connection States..." -ForegroundColor Yellow
try {
    $connections = Get-NetTCPConnection
    $grouped = $connections | Group-Object -Property State | Sort-Object -Property Count -Descending
    foreach ($grp in $grouped) {
        $color = if ($grp.Name -eq 'Established') { 'Green' } elseif ($grp.Name -eq 'TimeWait' -and $grp.Count -gt 5000) { 'Red' } else { 'White' }
        Write-Host ("    {0,-15}: {1,6}" -f $grp.Name, $grp.Count) -ForegroundColor $color
    }
    Write-Host ("    {0,-15}: {1,6}" -f "TOTAL", $connections.Count) -ForegroundColor Cyan
} catch {
    Write-Host "    Failed to enumerate TCP connections: $_" -ForegroundColor Red
}

# 4. WSL Running Distros
Write-Host "`n[*] Running WSL Distros..." -ForegroundColor Yellow
try {
    $wslRunning = wsl.exe --list --running
    $wslRunning | ForEach-Object { Write-Host "    $_" }
} catch {
    Write-Host "    wsl.exe query failed: $_" -ForegroundColor Red
}

Write-Host "`n[+] Diagnostic complete." -ForegroundColor Cyan
