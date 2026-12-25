# Starts the 12-month paper run of the frozen champion against the VN30 ETF.
#   powershell -File scripts/start_paper_run.ps1 -On 2031-01-06
# Refreshes prices, freezes the champion from that day (today or later), then
# registers the two Monday jobs. No order ever reaches a broker.
#   powershell -File scripts/start_paper_run.ps1 -DryRun
# Rehearses on 2021 dates in a scratch folder and schedules nothing.

param(
    [string]$On = "",
    [switch]$DryRun,
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest"
)

$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot)
foreach ($program in "python", "vnq") {
    if (-not (Get-Command $program -ErrorAction SilentlyContinue)) { Write-Host "error: $program is not on PATH"; exit 1 }
}

if ($DryRun) {
    $state = Join-Path ([System.IO.Path]::GetTempPath()) ("vnq-paper-dry-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
    & vnq paper start --on 2021-01-04 --dry-run --root $Root --state-dir $state
    if ($LASTEXITCODE -ne 0) { exit 1 }
    foreach ($day in "2021-02-05", "2021-03-31", "2021-06-30") {
        & vnq paper step --on $day --root $Root --state-dir $state
        if ($LASTEXITCODE -ne 0) { exit 1 }
    }
    Write-Host "Dry run finished. Nothing was scheduled. Record: $state"
    exit 0
}

if (-not $On) { Write-Host "error: give the first day, for example -On 2031-01-06, or use -DryRun"; exit 1 }
& python scripts/backfill_universe.py --refresh --root $Root
if ($LASTEXITCODE -ne 0) { Write-Host "error: the price refresh failed; nothing was started"; exit 1 }
& vnq paper start --on $On --root $Root --state-dir "$Root/paper"
if ($LASTEXITCODE -ne 0) { exit 1 }
$ErrorActionPreference = "Stop"
& "$PSScriptRoot/register_p0_task.ps1" -Root $Root -BackupDrive "$Root/backups" -LogFile "$Root/logs/p0-archive.log"
& "$PSScriptRoot/register_p6_task.ps1" -Root $Root -LogFile "$Root/logs/p6-weekly.log"
exit 0
