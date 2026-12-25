# Registers the weekly P6 paper-trading cycle in Windows Task Scheduler.
# The task runs scripts/run_p6_weekly.ps1 (Monday 07:30 ICT),
# which refreshes prices and records one week of the paper run.
# "Run ASAP after missed start" is StartWhenAvailable.
# Registration is user-level (Interactive, Limited) — no elevation needed.

param(
    [string]$TaskName = "vnq-weekly-paper",
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/p6-weekly.log",
    [string]$WorkingDirectory = "C:\Users\tukum\Downloads\viet-stonk",
    [string]$DayOfWeek = "Monday",
    [string]$At = "07:30"
)

$ErrorActionPreference = "Stop"

$scriptPath = Join-Path $WorkingDirectory "scripts\run_p6_weekly.ps1"
if (-not (Test-Path $scriptPath)) { throw "Runner script not found: $scriptPath" }

$actionArg = "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`" -Root `"$Root`" -LogFile `"$LogFile`""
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
    -Description "vnq P6 weekly paper cycle (scripts/run_p6_weekly.ps1): refreshes prices and records one week of the paper run. Sends no orders." `
    -Force | Out-Null

Write-Host "Registered task '$TaskName': weekly $DayOfWeek at $At, StartWhenAvailable, running: powershell.exe $actionArg"
