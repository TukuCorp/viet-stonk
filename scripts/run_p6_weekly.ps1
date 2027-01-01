# Weekly paper job: refresh prices, then record one week of the paper run.
# 1. `backfill_universe.py --refresh` brings the clean store up to date.
# 2. `vnq paper step` replays the frozen champion to the newest session and
#    appends one row of index numbers. No order is proposed or sent.
# 3. `vnq paper health` checks the record: missed weeks, drawdown, stale filings.
# 4. With -PublishPage only: `vnq paper page` writes docs/paper.html, index numbers only. It stops if a
#    stock code appears. Nothing is committed or pushed here.
# Every part runs even if the one before it failed. Any failure fails the job.
# Started once by scripts/start_paper_run.ps1; registered by register_p6_task.ps1.

param(
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/p6-weekly.log",
    [string]$PageFile = "docs/paper.html",
    [switch]$PublishPage
)

$ErrorActionPreference = "Continue"  # PowerShell 5.1 turns any stderr line into a fatal error under Stop
Set-Location (Split-Path $PSScriptRoot)  # the champion is loaded by its path in the repo
New-Item -ItemType Directory -Path (Split-Path $LogFile) -Force | Out-Null

function Invoke-Logged {
    param([string]$Program, [string[]]$Arguments)
    $global:LASTEXITCODE = 1  # stays 1 if the program is missing
    & $Program @Arguments 2>&1 | ForEach-Object {
        $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $_
        Add-Content -Path $LogFile -Value $line -Encoding UTF8
        Write-Host $line
    }
    return $LASTEXITCODE
}

$refresh = Invoke-Logged "python" @("scripts/backfill_universe.py", "--refresh", "--root", $Root)
$step = Invoke-Logged "vnq" @("paper", "step", "--root", $Root, "--state-dir", "$Root/paper")
$health = Invoke-Logged "vnq" @("paper", "health", "--root", $Root, "--state-dir", "$Root/paper")
$page = 0
if ($PublishPage) { $page = Invoke-Logged "vnq" @("paper", "page", "--state-dir", "$Root/paper", "--out", $PageFile) }
if ($refresh -ne 0 -or $step -ne 0 -or $health -ne 0 -or $page -ne 0) { exit 1 }
exit 0
