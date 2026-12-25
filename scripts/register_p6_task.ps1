# Registers the weekly P6 paper-trading cycle in Windows Task Scheduler.
# The task runs scripts/run_p6_weekly.ps1 (Monday 07:30 ICT),
# which refreshes the PIT store with `vnq archive` and generates the
# week's paper proposals + human approve list with `vnq paper propose`.
# "Run ASAP after missed start" is StartWhenAvailable.
# Registration is user-level (Interactive, Limited) — no elevation needed.
# NOTE: this file only registers the task when run explicitly; the
# weekly runner and this registrar were parse-checked, not executed,
# when the P6 lane landed (see p57-p6.md notes).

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
    -Description "vnq P6 weekly paper cycle (scripts/run_p6_weekly.ps1): vnq archive refreshes the PIT store, vnq paper propose generates board-lot proposals and the approve list for human approval (Circular 121) before any execution." `
    -Force | Out-Null

Write-Host "Registered task '$TaskName': weekly $DayOfWeek at $At, StartWhenAvailable, running: powershell.exe $actionArg"
