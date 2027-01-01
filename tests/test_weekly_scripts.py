"""The Windows weekly jobs, run for real against stub programs.

No Drive upload, no network and no scheduled task: Register-ScheduledTask is aliased to a stub.
"""

import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from vnq.backup import backup

SCRIPTS = Path(__file__).parents[1] / "scripts"
DRIVE_OK = '@echo {"id":"file1","files":[{"id":"folder1"}]}'
windows_only = pytest.mark.skipif(sys.platform != "win32", reason="Windows Task Scheduler jobs")


class Jobs:
    """Stub `vnq`, `python` and Drive client that log their arguments and exit as told."""

    def __init__(self, root: Path):
        self.root, self.log, self.backups = root, root / "calls.log", root / "store" / "backups"
        self.backups.mkdir(parents=True)
        self.bin = root / "bin"
        self.bin.mkdir()
        self.stub("drive", 0)
        for name in ("vnq", "python"):
            self.stub(name, 0)

    def stub(self, name: str, code: int, only: str = "") -> None:
        """`only` limits a failure to one subcommand, e.g. `vnq paper health`."""
        # Python tools warn on stderr all the time; that must not stop a job.
        answer = DRIVE_OK if name == "drive" and code == 0 else "@echo a warning 1>&2"
        leave = f'@if "%2"=="{only}" (echo {only} failed& exit /b {code})\n@exit /b 0' if only else f"@exit /b {code}"
        text = f'@echo {name} %*>>"{self.log}"\n{answer}\n{leave}\n'
        (self.bin / f"{name}.cmd").write_text(text, encoding="ascii")

    def zip(self, name: str) -> Path:
        path = self.backups / f"vnq-raw-{name}.zip"
        path.write_bytes(b"zip")
        return path

    def run(self, script: str, *args: str) -> subprocess.CompletedProcess:
        self.log.write_text("", encoding="ascii")
        names = ["Register-ScheduledTask", *(f"New-ScheduledTask{n}" for n in ("Action", "Trigger", "SettingsSet", "Principal"))]
        stub = "function global:Stub { Add-Content $env:STUB_LOG ('register ' + ($args -join ' ')) }; "
        stub += "; ".join(f"Set-Alias -Scope Global {n} Stub" for n in names)
        command = f"{stub}; & '{SCRIPTS / script}' {' '.join(args)}; exit $LASTEXITCODE"
        # Only the stubs and Windows itself: a real vnq must never be reachable from here.
        system = os.path.join(os.environ["SystemRoot"], "System32")
        path = os.pathsep.join([str(self.bin), system, os.path.join(system, "WindowsPowerShell", "v1.0")])
        env = {**os.environ, "PATH": path, "STUB_LOG": str(self.log)}
        return subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
            capture_output=True, text=True, env=env, timeout=120,
        )

    def archive(self) -> subprocess.CompletedProcess:
        store = self.root / "store"
        return self.run("run_p0_archive.ps1", "-Root", f"'{store}'", "-BackupDrive", f"'{self.backups}'",
                        "-LogFile", f"'{store / 'p0.log'}'", "-GwsExe", f"'{self.bin / 'drive.cmd'}'")

    def calls(self, prefix: str) -> list[str]:
        return [line for line in self.log.read_text("utf-8-sig").splitlines() if line.startswith(prefix)]


@pytest.fixture
def jobs(tmp_path) -> Jobs:
    return Jobs(tmp_path)


@windows_only
def test_backup_uploads_when_a_source_fails_and_the_failure_is_reported(jobs) -> None:
    new = jobs.zip("20240108-000000")
    jobs.stub("vnq", 1)
    done = jobs.archive()
    assert [c for c in jobs.calls("drive") if "--upload" in c and new.name in c]
    assert done.returncode == 1, done.stdout + done.stderr
    assert "vnq archive failed" in done.stdout
    assert new.with_name(new.name + ".uploaded").is_file()


@windows_only
def test_only_backups_not_yet_on_drive_are_uploaded(jobs) -> None:
    old, new = jobs.zip("20240101-000000"), jobs.zip("20240108-000000")
    old.with_name(old.name + ".uploaded").write_text("file0")
    jobs.stub("drive", 3)
    assert jobs.archive().returncode != 0
    assert not new.with_name(new.name + ".uploaded").exists()
    jobs.stub("drive", 0)
    assert jobs.archive().returncode == 0  # the failed upload is retried
    uploads = [c for c in jobs.calls("drive") if "--upload" in c]
    assert len(uploads) == 1 and new.name in uploads[0]
    assert jobs.archive().returncode == 0
    assert jobs.calls("drive") == []  # nothing left, so Drive is not contacted


@windows_only
@pytest.mark.parametrize(("script", "steps"), [
    ("run_p6_weekly.ps1", ["paper step", "paper health"]), ("run_arena_weekly.ps1", ["arena step"]),
])
def test_weekly_job_refreshes_then_steps_even_if_the_refresh_has_a_failure(jobs, script, steps) -> None:
    args = ("-Root", f"'{jobs.root / 'store'}'", "-LogFile", f"'{jobs.root / 'p6.log'}'")
    assert jobs.run(script, *args).returncode == 0
    order = [" ".join(c.split()[:3]) for c in jobs.log.read_text("utf-8-sig").splitlines()]
    assert order == ["python scripts/backfill_universe.py --refresh", *(f"vnq {step}" for step in steps)]
    jobs.stub("python", 1)
    assert jobs.run(script, *args).returncode == 1
    assert len(jobs.calls("vnq")) == len(steps)


@windows_only
def test_the_paper_job_fails_and_says_why_when_the_run_is_unhealthy(jobs) -> None:
    log, store = jobs.root / "p6.log", jobs.root / "store"
    args = ("-Root", f"'{store}'", "-LogFile", f"'{log}'")
    assert jobs.run("run_p6_weekly.ps1", *args).returncode == 0
    assert jobs.calls("vnq")[-1] == f"vnq paper health --root {store} --state-dir {store}/paper"
    assert "health failed" not in log.read_text("utf-8-sig")
    jobs.stub("vnq", 1, only="health")
    assert jobs.run("run_p6_weekly.ps1", *args).returncode == 1
    assert "health failed" in log.read_text("utf-8-sig")
    jobs.stub("vnq", 1, only="step")  # a failed step still gets its health check
    assert jobs.run("run_p6_weekly.ps1", *args).returncode == 1
    assert "paper health" in jobs.calls("vnq")[-1]


@windows_only
def test_one_command_starts_the_run_and_a_dry_run_schedules_nothing(jobs) -> None:
    root = ("-Root", f"'{jobs.root / 'store'}'")
    done = jobs.run("start_paper_run.ps1", "-On", "2031-01-06", *root)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "paper start --on 2031-01-06" in jobs.calls("vnq")[0]
    assert len([c for c in jobs.calls("register") if "-TaskName" in c]) == 2
    assert not [c for c in jobs.calls("register") if "-PublishPage" in c]
    jobs.run("start_paper_run.ps1", "-On", "2031-01-06", "-PublishPage", *root)
    assert len([c for c in jobs.calls("register") if "-PublishPage" in c]) == 1

    done = jobs.run("start_paper_run.ps1", "-DryRun", *root)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "--dry-run" in jobs.calls("vnq")[0] and "paper step" in jobs.calls("vnq")[-1]
    assert jobs.calls("register") == [] and jobs.calls("python") == []

    jobs.stub("vnq", 1)  # a refused start must not schedule anything
    assert jobs.run("start_paper_run.ps1", "-On", "2031-01-06", *root).returncode == 1
    assert jobs.calls("register") == []


@windows_only
def test_a_check_says_what_a_start_would_do_and_changes_nothing(jobs) -> None:
    store = jobs.root / "store"
    (store / "tables" / "bars_daily").mkdir(parents=True)
    args = ("-Check", "-Root", f"'{store}'", "-GwsExe", f"'{jobs.bin / 'drive.cmd'}'")
    before = sorted(jobs.root.rglob("*"))
    done = jobs.run("start_paper_run.ps1", "-On", "2031-01-06", "-PublishPage", *args)
    assert done.returncode == 0, done.stdout + done.stderr
    for text in ("would refresh first", "'vnq-weekly-archive'", "'vnq-weekly-paper'", "-PublishPage", "Ready. Nothing was changed"):
        assert text in done.stdout
    assert jobs.calls("vnq") == [f"vnq paper start --on 2031-01-06 --check --root {store.as_posix()} --state-dir {store.as_posix()}/paper"]
    assert jobs.calls("register") == jobs.calls("python") == jobs.calls("drive") == []
    assert sorted(jobs.root.rglob("*")) == sorted({*before, jobs.log})

    jobs.stub("vnq", 1)
    done = jobs.run("start_paper_run.ps1", "-On", "2031-01-06", *args)
    assert done.returncode == 1 and "NOT READY" in done.stdout and "Ready." not in done.stdout
    assert jobs.calls("register") == []


@windows_only
def test_the_weekly_job_writes_the_page_only_when_asked(jobs) -> None:
    store, page = jobs.root / "store", jobs.root / "docs" / "paper.html"
    args = ("-Root", f"'{store}'", "-LogFile", f"'{jobs.root / 'p6.log'}'", "-PageFile", f"'{page}'")
    assert jobs.run("run_p6_weekly.ps1", *args).returncode == 0
    assert not [c for c in jobs.calls("vnq") if "page" in c]
    assert jobs.run("run_p6_weekly.ps1", "-PublishPage", *args).returncode == 0
    assert jobs.calls("vnq")[-1] == f"vnq paper page --state-dir {store}/paper --out {page}"
    jobs.stub("vnq", 1, only="page")  # as when a stock code is found
    assert jobs.run("run_p6_weekly.ps1", "-PublishPage", *args).returncode == 1
    assert not re.search(r"\bgit\b", (SCRIPTS / "run_p6_weekly.ps1").read_text("utf-8")), "the job may not commit or push"


@windows_only
def test_one_command_starts_the_arena_and_a_refused_start_schedules_nothing(jobs) -> None:
    args = ("-On", "2031-01-06", "-Root", f"'{jobs.root / 'store'}'")
    assert jobs.run("start_arena.ps1", *args).returncode == 1, "opencode and claude are not installed here"
    jobs.stub("opencode", 0)
    jobs.stub("claude", 0)
    done = jobs.run("start_arena.ps1", *args)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "--refresh" in jobs.calls("python")[0] and "arena start --on 2031-01-06" in jobs.calls("vnq")[0]
    job, trigger = ([c for c in jobs.calls("register") if key in c] for key in ("vnq-weekly-arena", "-At 18:00"))
    assert len(job) == len(trigger) == 1
    assert "-Delay" in jobs.calls("register")[0], "a caught-up arena job must let the paper job go first"
    for broken in ("vnq", "python"):
        jobs.stub(broken, 1)
        assert jobs.run("start_arena.ps1", *args).returncode == 1
        assert jobs.calls("register") == []


@windows_only
def test_a_missing_program_fails_the_job_and_schedules_nothing(jobs) -> None:
    (jobs.bin / "vnq.cmd").unlink()
    root = ("-Root", f"'{jobs.root / 'store'}'")
    assert jobs.run("run_p6_weekly.ps1", *root, "-LogFile", f"'{jobs.root / 'p6.log'}'").returncode == 1
    assert jobs.run("start_paper_run.ps1", "-On", "2031-01-06", *root).returncode == 1
    assert jobs.calls("register") == []


def _names(path: Path) -> set[str]:
    with zipfile.ZipFile(path) as archive:
        return {name for name in archive.namelist() if not name.endswith("/")}


def test_backups_hold_only_what_changed_since_the_last_one(tmp_path, monkeypatch) -> None:
    raw, dest = tmp_path / "raw" / "src", tmp_path / "backups"
    raw.mkdir(parents=True)
    week = [datetime(2024, 1, 1 + 7 * i, tzinfo=timezone.utc) for i in range(4)]

    def put(name: str, at: datetime) -> None:
        (raw / name).write_text(name)
        os.utime(raw / name, (at.timestamp(), at.timestamp()))

    put("a.bin", week[0] - timedelta(hours=1))
    first = backup(tmp_path, dest, week[0])
    put("b.bin", week[0] + timedelta(minutes=1))  # written while the first backup was still zipping
    second = backup(tmp_path, dest, week[1])
    assert _names(first) == {"raw/src/a.bin"} and _names(second) == {"raw/src/b.bin"}
    assert backup(tmp_path, dest, week[2]) is None

    put("c.bin", week[2])

    def full_disk(*args, **kwargs):
        raise OSError("disk full")

    with monkeypatch.context() as broken:
        broken.setattr(zipfile.ZipFile, "write", full_disk)
        with pytest.raises(OSError, match="disk full"):
            backup(tmp_path, dest, week[2])
    assert len(list(dest.glob("*.zip"))) == 2, "a half-written backup must not count"
    assert _names(backup(tmp_path, dest, week[3])) == {"raw/src/c.bin"}
