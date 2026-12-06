# Brief: `vnq-ops-drive` — Wire Weekly P0 Task Scheduler + `gws` Google Drive Raw Backup

## Goal
Activate the weekly P0 archiver and Google Drive raw backup (DEC-010, Q-002) in `C:\Users\tukum\Downloads\viet-stonk`:
1. Verify `gws` CLI access to Google Drive (work account `tah@allotropevc.com`) using a read-only API call first — **NEVER run `gws auth login`**!
2. Create `scripts/run_p0_archive.ps1` that:
   - Runs `vnq archive --root C:/Users/tukum/Downloads/viet-stonk/data --backup-drive C:/Users/tukum/Downloads/viet-stonk/data/backups`
   - Uploads the newly created `vnq-raw-*.zip` backup to a Google Drive folder named `vnq-raw-backups` using the native `C:/Users/tukum/AppData/Roaming/npm/node_modules/@googleworkspace/cli/bin/gws.exe` binary (or `gws` with proper PowerShell argument quoting — test the exact upload on a tiny smoke zip or verify folder lookup!).
   - Logs output with timestamps to `data/logs/p0-archive.log`.
3. Update `scripts/register_p0_task.ps1` so it registers the weekly Windows Task Scheduler task `vnq-weekly-archive` pointing to `scripts/run_p0_archive.ps1` with `StartWhenAvailable` ("run ASAP after missed start", DEC-010) and **execute `scripts/register_p0_task.ps1`** to register the task!
4. Verify with `Get-ScheduledTask -TaskName "vnq-weekly-archive" | Format-List TaskName, State, Settings, Triggers, Actions`.

## File Ownership (strict — `vnq-sources-fix` runs in parallel on `src/vnq/sources/`)
- **You own (may edit/create):**
  - `scripts/run_p0_archive.ps1` (new)
  - `scripts/register_p0_task.ps1` (update)
  - `vnq-ops-drive.md` (your concise summary)
- **Do NOT touch:** `src/vnq/`, `tests/`, `pyproject.toml`, `docs/`, `research/`, or repo-root `trials.tsv`.

## Windows & `gws` Rules
- PowerShell 5.1: chain with `;` or `if ($?) { ... }`, never `&&`.
- Native `gws.exe` path: `C:\Users\tukum\AppData\Roaming\npm\node_modules\@googleworkspace\cli\bin\gws.exe`.
- Test Drive access first with a real read call (e.g., list 3 files). If `gws` Drive works, find or create folder `vnq-raw-backups` and verify its folder ID; test uploading a small verification file or zip (and clean up any test file if needed).
- Parse-check both `.ps1` scripts with PowerShell AST (`[System.Management.Automation.Language.Parser]::ParseFile(...)`) and confirm zero parse errors.
- Confirm `Get-ScheduledTask -TaskName "vnq-weekly-archive"` succeeds after registration.

## Constraints & Checks
- Write a concise summary to `vnq-ops-drive.md` with:
  - `gws` Drive verification result + `vnq-raw-backups` folder ID
  - Exact `Get-ScheduledTask` output proving registration
  - Any caveats (e.g., if UAC/admin is needed for any setting, use user-level registration without requiring elevation).
- **Last action:** `hc send t163 "vnq-ops-drive finished: task registered and gws Drive backup wired, summary in vnq-ops-drive.md"`.
