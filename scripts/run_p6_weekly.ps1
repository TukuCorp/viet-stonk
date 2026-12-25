# Weekly P6 paper-trading cycle (Phase P6, G1).
# 1. Refreshes the PIT store with `vnq archive`.
# 2. Generates this week's board-lot paper proposals with
#    `vnq paper propose` (strategy target weights -> ProposedOrders,
#    sells first capped at settled shares, 10% ADTV cap) and writes the
#    human approve list (approve_list_<YYYYMMDD>.json + .html) into the
#    paper state directory for Circular 121 approval.
# NOTHING is executed at a broker here: a human approves every order
# line in the approve-list UI (`vnq approve serve`) before any fill.
# Output is logged with timestamps to data/honest/logs/p6-weekly.log.
# Registration lives in scripts/register_p6_task.ps1 (not run by this file).

param(
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$StateDir = "",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/p6-weekly.log",
    [string]$Strategy = "c1_etf_trend",
    [string]$Cost = "ssi",
    [string]$Params = "{}",
    [switch]$SkipArchive
)

$ErrorActionPreference = "Stop"

if (-not $StateDir) { $StateDir = Join-Path $Root "paper" }

function Write-Log {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
    Write-Host $line
}

function Invoke-Vnq {
    # Runs `vnq` with the given arguments, logging output line by line.
    # Returns the child exit code (the caller decides how to fail).
    param([string[]]$VnqArgs)
    $vnq = Get-Command vnq -ErrorAction SilentlyContinue
    if (-not $vnq) { throw "vnq not found on PATH; cannot run vnq $($VnqArgs -join ' ')" }
    Write-Log "Running: vnq $($VnqArgs -join ' ')"
    $output = & $vnq.Source @VnqArgs 2>&1
    $code = $LASTEXITCODE
    foreach ($line in $output) { Write-Log "$line" }
    return $code
}

# --- Setup: log + paper state directories ----------------------------------
$logDir = Split-Path -Parent $LogFile
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
if (-not (Test-Path $StateDir)) { New-Item -ItemType Directory -Path $StateDir -Force | Out-Null }

Write-Log "run_p6_weekly started: root=$Root stateDir=$StateDir strategy=$Strategy cost=$Cost skipArchive=$SkipArchive"

# --- 1. Refresh the PIT store ----------------------------------------------
if (-not $SkipArchive) {
    $code = Invoke-Vnq @("archive", "--root", $Root)
    if ($code -ne 0) {
        Write-Log "ERROR: vnq archive failed with exit code $code; proposals skipped."
        exit $code
    }
    Write-Log "vnq archive completed successfully."
} else {
    Write-Log "SkipArchive set: generating proposals from the existing store only."
}

# --- 2. Generate weekly paper proposals + approve list ----------------------
$today = Get-Date -Format "yyyy-MM-dd"
$stamp = Get-Date -Format "yyyyMMdd"
$code = Invoke-Vnq @(
    "paper", "propose",
    "--root", $Root,
    "--state-dir", $StateDir,
    "--strategy", $Strategy,
    "--cost", $Cost,
    "--params", $Params,
    "--date", $today
)
if ($code -ne 0) {
    Write-Log "ERROR: vnq paper propose failed with exit code $code."
    exit $code
}

$html = Join-Path $StateDir "approve_list_$stamp.html"
if (-not (Test-Path $html)) {
    Write-Log "ERROR: approve-list HTML not found at $html after vnq paper propose."
    exit 1
}
Write-Log "Approve list written: $html"
Write-Log "Review and approve each line (Circular 121) with: vnq approve serve --state-dir $StateDir --date $today"
Write-Log "run_p6_weekly finished successfully."
