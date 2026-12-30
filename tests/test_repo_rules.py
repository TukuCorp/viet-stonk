"""Repo rules: 1,000-line file cap and registry invariants (DEC-016, design section 5)."""

from pathlib import Path

from vnq.sources import SOURCES
from vnq.store import TABLES

ROOT = Path(__file__).resolve().parents[1]
MAX_LINES = 1000
ALLOWED_ROOT_MD = frozenset({"README.md", "CLAUDE.md", "activeContext.md"})


def _py_files() -> list[Path]:
    files: list[Path] = []
    for sub in ("src", "tests"):
        files.extend(sorted((ROOT / sub).rglob("*.py")))
    return files


def test_every_code_file_within_line_cap() -> None:
    offenders = []
    for path in _py_files():
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > MAX_LINES:
            offenders.append(f"{path.relative_to(ROOT)}: {lines} lines")
    assert not offenders, "files over 1,000 lines: " + "; ".join(offenders)


def test_tables_registry_exact() -> None:
    assert tuple(TABLES) == (
        "bars_daily",
        "adj_factors",
        "fund_nav",
        "listings",
        "delistings",
        "news",
        "filings",
    )


def test_sources_registry_unique_and_p0_present() -> None:
    names = [s.name for s in SOURCES]
    assert len(names) == len(set(names)), f"duplicate source names: {names}"
    p0 = {"fmarket", "vinacapital", "dragon", "vnexpress_rss", "ssc_filings"}
    assert p0.issubset(set(names)), f"P0 sources missing from registry: {names}"


def test_every_source_has_golden_fixture() -> None:
    problems = []
    for source in SOURCES:
        golden_dir = ROOT / "tests" / "golden" / source.name
        fixtures = [p for p in golden_dir.rglob("*") if p.is_file()] if golden_dir.is_dir() else []
        if not fixtures:
            problems.append(source.name)
    assert not problems, f"sources without a golden fixture: {problems}"


def test_claude_md_encodes_project_rules() -> None:
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    for needle in ("DEC-007", "trials.tsv", "1,000", "import-linter", "append-only"):
        assert needle in text, f"CLAUDE.md is missing {needle!r}"


def test_root_markdown_files_allowed() -> None:
    found = {p.name for p in ROOT.glob("*.md")}
    extra = sorted(found - ALLOWED_ROOT_MD)
    assert not extra, (
        f"unexpected Markdown files in repo root ({len(extra)}): "
        + ", ".join(extra)
        + "; move lane notes to research/lanes/"
    )
