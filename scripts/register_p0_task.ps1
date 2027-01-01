# Registers the weekly P0 archiver in Windows Task Scheduler.
# The task runs scripts/run_p0_archive.ps1, which runs `vnq archive`
# and uploads new vnq-raw-*.zip backups to Google Drive
# (folder `vnq-raw-backups`, DEC-010 / Q-002).
# "Run ASAP after missed start" is StartWhenAvailable (DEC-010).
# Registration is user-level (Interactive, Limited) — no elevation needed.

param(
    [string]$TaskName = "vnq-weekly-archive",
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$BackupDrive = "C:/Users/tukum/Downloads/viet-stonk/data/honest/backups",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/p0-archive.log",
    [string]$WorkingDirectory = "C:\Users\tukum\Downloads\viet-stonk",
    [string]$DayOfWeek = "Monday",
    [string]$At = "07:00",
    [switch]$Check  # say what would be registered, and stop
)

$ErrorActionPreference = "Stop"

$scriptPath = Join-Path $WorkingDirectory "scripts\run_p0_archive.ps1"
if (-not (Test-Path $scriptPath)) { throw "Runner script not found: $scriptPath" }

$actionArg = "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`" -Root `"$Root`" -BackupDrive `"$BackupDrive`" -LogFile `"$LogFile`""
if ($Check) {
    $old = if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) { " (replaces the task of that name)" } else { "" }
    Write-Host "would schedule '$TaskName'${old}: weekly $DayOfWeek at $At, powershell.exe $actionArg"
    return
}
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $actionArg -WorkingDirectory $WorkingDirectory
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $DayOfWeek -At $At
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Principal $principal `
    -Description "vnq P0 weekly archive + Google Drive raw backup (scripts/run_p0_archive.ps1): Fmarket/VinaCapital/Dragon NAV, VnExpress RSS, SSC filings into the PIT store; new vnq-raw-*.zip files uploaded to Drive folder vnq-raw-backups." `
    -Force | Out-Null

Write-Host "Registered task '$TaskName': weekly $DayOfWeek at $At, StartWhenAvailable, running: powershell.exe $actionArg"
