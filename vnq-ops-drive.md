# vnq-ops-drive — Weekly P0 Task Scheduler + gws Drive Raw Backup

Done 2026-12-06. Files: new `scripts/run_p0_archive.ps1`, updated `scripts/register_p0_task.ps1`, this summary. No other files touched.

## What was wired

- `scripts/run_p0_archive.ps1` (defaults): runs
  `vnq archive --root C:/Users/tukum/Downloads/viet-stonk/data --backup-drive C:/Users/tukum/Downloads/viet-stonk/data/backups`,
  finds the newest `vnq-raw-*.zip` in `data/backups`, finds-or-creates Drive folder `vnq-raw-backups`, and uploads the zip via the native `gws.exe` (`C:\Users\tukum\AppData\Roaming\npm\node_modules\@googleworkspace\cli\bin\gws.exe`, `drive files create --upload`). All output is timestamp-logged to `data/logs/p0-archive.log`. Switches: `-SkipArchive` (upload newest existing zip only), `-SkipUpload` (archive only).
- `scripts/register_p0_task.ps1`: registers task **`vnq-weekly-archive`** → `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "...\scripts\run_p0_archive.ps1" -Root ... -BackupDrive ... -LogFile ...`, weekly **Monday 07:00**, `StartWhenAvailable`, principal Interactive/Limited (user-level, no elevation). **Executed** — registration succeeded (exit 0). Fixed a pre-existing bug en route: `-DayOfWeek` → `-DaysOfWeek` (the old script had never run successfully).

## gws Drive verification (work account `tah@allotropevc.com`, no `gws auth login` run)

- Read-only call first: `drive files list --params {"pageSize":3,...}` via native `gws.exe` → exit 0, returned live files (e.g. `2026 SLC Grant Background info`).
- Folder lookup `name='vnq-raw-backups' and mimeType='application/vnd.google-apps.folder'` → none; created it:
  - **Folder ID: `1SECpiAbGDMZAdLObizMfLH1G86Yd4vWZ`** (verified by a later lookup returning exactly this folder).
- Upload smoke tests (tiny zip, created in the target cwd, uploaded, `files get`-verified, then deleted from Drive; local copies removed):
  - Python/nativ­e-exe route: uploaded `14KJO6Yy3sWrKepEU1U5RH1igPW0JEnwz`, verified size/parents, deleted.
  - Full PowerShell route: `run_p0_archive.ps1 -SkipArchive` on dummy `vnq-raw-20990101-smoke.zip` → uploaded as Drive file `1dV9Yz7WWUXwxPx2hGJJbZcfeJ6o4_FTG` into folder `1SECpiAbGDMZAdLObizMfLH1G86Yd4vWZ`, `files get` confirmed (144 bytes, `application/zip`), then deleted from Drive and locally. Log lines are in `data/logs/p0-archive.log`.
  - The full `vnq archive` network fetch was **not** run as a smoke test; only the upload path was exercised end-to-end. The first real archive+upload happens on the task's schedule (or any manual run of the script).

## Scheduled task verification (exact output)

`Get-ScheduledTask -TaskName "vnq-weekly-archive" | Format-List TaskName, State, Settings, Triggers, Actions`

```
TaskName : vnq-weekly-archive
State    : Ready
Settings : MSFT_TaskSettings3
Triggers : {MSFT_TaskWeeklyTrigger}
Actions  : {MSFT_TaskExecAction}
```

Expanded detail: `StartWhenAvailable : True`; trigger `Enabled=True, DaysOfWeek=2 (Monday), WeeksInterval=1`; action `Execute=powershell.exe`, `WorkingDirectory=C:\Users\tukum\Downloads\viet-stonk`; principal `UserId=tukum, LogonType=Interactive, RunLevel=Limited`.

Both `.ps1` scripts pass `[System.Management.Automation.Language.Parser]::ParseFile(...)` with **0 parse errors**.

## Caveats

- **No UAC/admin needed**: registration is per-user (Interactive, Limited) and succeeded unelevated.
- PowerShell 5.1 native-argument quoting is hostile: inline JSON loses its quotes, and array splatting splits JSON arguments on spaces (`gws` reported `unexpected argument '='`). `Invoke-Gws` therefore passes arguments via `ProcessStartInfo` (each quoted, inner quotes escaped) — proven against the live API for list/create/upload.
- `gws --upload` requires the file inside the child's current directory; the script sets `ProcessStartInfo.WorkingDirectory` to `data/backups` and uploads by bare file name (`Push-Location` alone does not affect a child process).
- The scheduled run assumes `vnq` resolves on the task's PATH (it resolves interactively to `...\Python314\Scripts\vnq.exe`); the script fails loudly in the log if not found.
- `gws files delete` drops a stray empty `download.html` in the cwd; the smoke-test artifact of that kind was removed.
