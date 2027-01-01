# Starts the 12-month paper run of the frozen champion against the VN30 ETF.
#   powershell -File scripts/start_paper_run.ps1 -On 2031-01-06
# Refreshes prices, freezes the champion from that day (today or later), then
# registers the two Monday jobs. No order ever reaches a broker.
#   powershell -File scripts/start_paper_run.ps1 -DryRun
# Rehearses on 2021 dates in a scratch folder and schedules nothing.
#   powershell -File scripts/start_paper_run.ps1 -On 2031-01-06 -Check
# Says what the start would freeze, refresh and schedule, and whether this machine is ready. Changes nothing.
#   -PublishPage lets the weekly job write docs/paper.html (index numbers only). Nothing is committed or pushed.

param(
    [string]$On = "",
    [switch]$DryRun,
    [switch]$Check,
    [switch]$PublishPage,
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$GwsExe = "C:\Users\tukum\AppData\Roaming\npm\node_modules\@googleworkspace\cli\bin\gws.exe"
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

if ($Check -and $DryRun) { Write-Error "use -Check or -DryRun, not both: a dry run writes a scratch folder"; exit 2 }
$Root = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Root) -replace "\\", "/"
$archiveJob = @{ Root = $Root; BackupDrive = "$Root/backups"; LogFile = "$Root/logs/p0-archive.log" }
$paperJob = @{ Root = $Root; LogFile = "$Root/logs/p6-weekly.log"; PublishPage = $PublishPage }

if (-not $On) { Write-Host "error: give the first day, for example -On 2031-01-06, or use -DryRun"; exit 1 }
if ($Check) {
    $problems = @()
    if (-not (Test-Path "$Root/tables/bars_daily")) { $problems += "no price store in $Root" }
    if (-not (Test-Path $GwsExe)) { $problems += "the Drive client is missing, so backups would stay on this disk: $GwsExe" }
    $free = (Get-PSDrive (Split-Path $Root -Qualifier).TrimEnd(":")).Free / 1GB
    if ($free -lt 2) { $problems += "only $([math]::Round($free, 1)) GB free on the disk" }
    & vnq paper start --on $On --check --root $Root --state-dir "$Root/paper"
    if ($LASTEXITCODE -ne 0) { $problems += "the run could not be frozen (see above)" }
    $ErrorActionPreference = "Stop"
    Write-Host "would refresh first: python scripts/backfill_universe.py --refresh --root $Root"
    & "$PSScriptRoot/register_p0_task.ps1" @archiveJob -Check
    & "$PSScriptRoot/register_p6_task.ps1" @paperJob -Check
    foreach ($problem in $problems) { Write-Host "NOT READY: $problem" }
    if ($problems) { exit 1 }
    Write-Host "Ready. Nothing was changed. To start, run the same command without -Check."
    exit 0
}
& python scripts/backfill_universe.py --refresh --root $Root
if ($LASTEXITCODE -ne 0) { Write-Host "error: the price refresh failed; nothing was started"; exit 1 }
& vnq paper start --on $On --root $Root --state-dir "$Root/paper"
if ($LASTEXITCODE -ne 0) { exit 1 }
$ErrorActionPreference = "Stop"
& "$PSScriptRoot/register_p0_task.ps1" @archiveJob
& "$PSScriptRoot/register_p6_task.ps1" @paperJob
exit 0
