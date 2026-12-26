# Weekly arena job: refresh prices, then `vnq arena step` (ask each model once, score everyone).
# Runs every weekday evening; a model is asked only once a week, on the first evening that has prices.
# The other evenings cover holidays and a machine that was off.
# A partly failed refresh is reported through the exit code but does not stop the step,
# which itself refuses stale prices. Started once by scripts/start_arena.ps1.

param(
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/arena.log",
    [int]$Delay = 0  # seconds; lets a paper job that is catching up at the same moment go first
)

$ErrorActionPreference = "Continue"  # PowerShell 5.1 turns any stderr line into a fatal error under Stop
Set-Location (Split-Path $PSScriptRoot)  # agent #37 is loaded by its path in the repo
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

# Two refreshes of one store at the same time can record a delisting twice, which the store then refuses.
Start-Sleep -Seconds $Delay
while ((Get-ScheduledTask -TaskName "vnq-weekly-paper" -ErrorAction SilentlyContinue).State -eq "Running") { Start-Sleep -Seconds 30 }

$refresh = Invoke-Logged "python" @("scripts/backfill_universe.py", "--refresh", "--root", $Root)
$step = Invoke-Logged "vnq" @("arena", "step", "--root", $Root, "--state-dir", "$Root/arena")
if ($refresh -ne 0 -or $step -ne 0) { exit 1 }
exit 0
