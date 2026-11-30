<#
.SYNOPSIS
    Repairs Windows OpenSSH key permissions and ACLs for ~/.ssh directory and key files.
#>
[CmdletBinding()]
param(
    [string]$SshDir = "$HOME\.ssh"
)

Write-Host "Checking SSH directory at: $SshDir" -ForegroundColor Cyan

if (-not (Test-Path -Path $SshDir)) {
    Write-Warning "Directory $SshDir does not exist."
    return
}

# Fix .ssh directory ACLs
Write-Host "Resetting ACLs on $SshDir..." -ForegroundColor Yellow
icacls.exe "$SshDir" /inheritance:r /grant:r "$($env:USERNAME):(OI)(CI)F" "SYSTEM:(OI)(CI)F" | Out-Null

# Fix individual private key files permissions (id_rsa, id_ed25519, etc.)
Get-ChildItem -Path $SshDir -File | ForEach-Object {
    $filePath = $_.FullName
    Write-Host "Fixing permissions for: $($_.Name)" -ForegroundColor Green
    icacls.exe "$filePath" /inheritance:r /grant:r "$($env:USERNAME):F" "SYSTEM:F" | Out-Null
}

Write-Host "SSH permissions successfully repaired!" -ForegroundColor Green
