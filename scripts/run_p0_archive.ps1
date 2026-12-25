# Weekly P0 archiver + Google Drive raw backup (DEC-010, Q-002).
# Runs `vnq archive` into the PIT store, then uploads the newest
# vnq-raw-*.zip backup to the `vnq-raw-backups` folder on Google Drive
# (work account tah@allotropevc.com) via the native gws.exe binary.
# Output is logged with timestamps to data/honest/logs/p0-archive.log.
#
# PowerShell 5.1 note: native-command arguments lose their double quotes
# and array splatting splits JSON on spaces, so Invoke-Gws passes arguments
# via ProcessStartInfo (each quoted, inner quotes escaped). Verified
# 2026-12-06 against the live Drive API.
# gws --upload also requires the file to be inside the current directory,
# so the upload runs with the backups folder as the working directory
# and a relative (file-name only) upload path.

param(
    [string]$Root = "C:/Users/tukum/Downloads/viet-stonk/data/honest",
    [string]$BackupDrive = "C:/Users/tukum/Downloads/viet-stonk/data/honest/backups",
    [string]$LogFile = "C:/Users/tukum/Downloads/viet-stonk/data/honest/logs/p0-archive.log",
    [string]$GwsExe = "C:\Users\tukum\AppData\Roaming\npm\node_modules\@googleworkspace\cli\bin\gws.exe",
    [string]$DriveFolderName = "vnq-raw-backups",
    [switch]$SkipArchive,
    [switch]$SkipUpload
)

$ErrorActionPreference = "Stop"

function Write-Log {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
    Write-Host $line
}

function Invoke-Gws {
    # Runs gws.exe with an argument list; returns stdout as one string.
    # Arguments are passed via ProcessStartInfo with each argument quoted
    # and inner double quotes backslash-escaped: PowerShell 5.1 array
    # splatting to a native command splits JSON arguments on spaces
    # (verified 2026-12-06, gws reported "unexpected argument '='").
    param([string[]]$GwsArgs, [string]$WorkingDirectory = "")
    $quoted = foreach ($a in $GwsArgs) { '"' + ($a -replace '"', '\"') + '"' }
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $GwsExe
    if ($WorkingDirectory) { $psi.WorkingDirectory = $WorkingDirectory }
    $psi.Arguments = ($quoted -join " ")
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $proc = [System.Diagnostics.Process]::Start($psi)
    $stdout = $proc.StandardOutput.ReadToEnd()
    $stderr = $proc.StandardError.ReadToEnd()
    $proc.WaitForExit()
    if ($proc.ExitCode -ne 0) {
        throw "gws failed (exit $($proc.ExitCode)): $($GwsArgs -join ' ') stdout=$stdout stderr=$stderr"
    }
    return $stdout.Trim()
}

# --- Setup: log + backup directories -------------------------------------
$logDir = Split-Path -Parent $LogFile
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
if (-not (Test-Path $BackupDrive)) { New-Item -ItemType Directory -Path $BackupDrive -Force | Out-Null }
if (-not (Test-Path $GwsExe)) { throw "gws.exe not found at $GwsExe" }

Write-Log "run_p0_archive started: root=$Root backupDrive=$BackupDrive skipArchive=$SkipArchive skipUpload=$SkipUpload"

# --- 1. Run the weekly archive -------------------------------------------
$archiveStart = Get-Date
if (-not $SkipArchive) {
    $vnq = Get-Command vnq -ErrorAction SilentlyContinue
    if (-not $vnq) { throw "vnq not found on PATH; cannot run archive" }
    Write-Log "Running: vnq archive --root $Root --backup-drive $BackupDrive"
    $output = & $vnq.Source archive --root $Root --backup-drive $BackupDrive 2>&1
    $code = $LASTEXITCODE
    foreach ($line in $output) { Write-Log "$line" }
    if ($code -ne 0) {
        Write-Log "ERROR: vnq archive failed with exit code $code; upload skipped."
        exit $code
    }
    Write-Log "vnq archive completed successfully."
} else {
    Write-Log "SkipArchive set: uploading newest existing backup only."
}

# --- 2. Find the newest raw backup zip ------------------------------------
$zip = Get-ChildItem -Path $BackupDrive -Filter "vnq-raw-*.zip" -File |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1
if (-not $zip) {
    Write-Log "ERROR: no vnq-raw-*.zip found in $BackupDrive; nothing to upload."
    exit 1
}
if (-not $SkipArchive -and $zip.LastWriteTime -lt $archiveStart.AddMinutes(-1)) {
    Write-Log "ERROR: newest backup $($zip.Name) predates this run (started $archiveStart); archive may not have produced a new zip."
    exit 1
}
Write-Log "Backup zip: $($zip.FullName) ($($zip.Length) bytes, modified $($zip.LastWriteTime))"

if ($SkipUpload) {
    Write-Log "SkipUpload set: done after archive."
    exit 0
}

# --- 3. Find or create the Drive folder -----------------------------------
$query = "name = '$DriveFolderName' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
$listParams = @{ q = $query; pageSize = 10; fields = "files(id,name,mimeType)" } | ConvertTo-Json -Compress
$listJson = Invoke-Gws @("drive", "files", "list", "--params", $listParams)
Write-Log "Drive folder lookup output: $listJson"
$folders = ($listJson | ConvertFrom-Json).files
if ($folders -and $folders.Count -gt 0) {
    $folderId = $folders[0].id
    Write-Log "Using existing Drive folder '$DriveFolderName' ($folderId)."
} else {
    $createBody = @{ name = $DriveFolderName; mimeType = "application/vnd.google-apps.folder" } | ConvertTo-Json -Compress
    $createParams = @{ supportsAllDrives = $true } | ConvertTo-Json -Compress
    $createJson = Invoke-Gws @("drive", "files", "create", "--params", $createParams, "--json", $createBody)
    Write-Log "Drive folder create output: $createJson"
    $folderId = ($createJson | ConvertFrom-Json).id
    if (-not $folderId) { throw "Folder create returned no id: $createJson" }
    Write-Log "Created Drive folder '$DriveFolderName' ($folderId)."
}

# --- 4. Upload the zip (gws requires the file inside the cwd) -------------
$uploadBody = @{ name = $zip.Name; parents = @($folderId) } | ConvertTo-Json -Compress
# ProcessStartInfo.WorkingDirectory sets the child cwd (Push-Location alone
# does not), so gws sees the zip inside its current directory as required.
$uploadJson = Invoke-Gws @("drive", "files", "create", "--json", $uploadBody, "--upload", $zip.Name, "--upload-content-type", "application/zip") -WorkingDirectory $BackupDrive
Write-Log "Drive upload output: $uploadJson"
$driveFileId = ($uploadJson | ConvertFrom-Json).id
Write-Log "Uploaded $($zip.Name) to Drive folder $folderId as file id $driveFileId."
Write-Log "run_p0_archive finished successfully."
