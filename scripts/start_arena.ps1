# Starts the weekly paper contest: language models, agent #37, the VN30 ETF and an equal-weight basket.
#   powershell -File scripts/start_arena.ps1 -On 2031-01-06
# Refreshes prices, freezes the entrants from that Monday (today or later), then registers one job
# for weekday evenings. No order ever reaches a broker.
# If registering the job fails, delete <root>/arena/arena.json and run this again.
# To stop: Unregister-ScheduledTask vnq-weekly-arena

param(
    [Parameter(Mandatory = $true)][string]$On,
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest"
)

$ErrorActionPreference = "Continue"
$repo = Split-Path $PSScriptRoot
Set-Location $repo
foreach ($program in "python", "vnq", "opencode", "claude") {
    if (-not (Get-Command $program -ErrorAction SilentlyContinue)) { Write-Host "error: $program is not on PATH"; exit 1 }
}
& python scripts/backfill_universe.py --refresh --root $Root
if ($LASTEXITCODE -ne 0) { Write-Host "error: the price refresh failed; nothing was started"; exit 1 }
& vnq arena start --on $On --root $Root --state-dir "$Root/arena"
if ($LASTEXITCODE -ne 0) { exit 1 }

$ErrorActionPreference = "Stop"
$run = "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\run_arena_weekly.ps1`" -Root `"$Root`" -LogFile `"$Root/logs/arena.log`" -Delay 120"
Register-ScheduledTask -TaskName "vnq-weekly-arena" -Force `
    -Action (New-ScheduledTaskAction -Execute "powershell.exe" -Argument $run -WorkingDirectory $repo) `
    -Trigger (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At "18:00") `
    -Settings (New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries) `
    -Principal (New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited) `
    -Description "Weekly paper contest (scripts/run_arena_weekly.ps1): asks each model once and scores everyone. Sends no orders." | Out-Null
Write-Host "Registered 'vnq-weekly-arena': Monday to Friday at 18:00, each model asked once a week. Log: $Root/logs/arena.log"
exit 0
