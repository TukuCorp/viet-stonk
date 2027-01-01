"""Defaults and argument parsers that every command shares."""

import argparse
import json
from datetime import date, datetime, timedelta, timezone

ICT = timezone(timedelta(hours=7), "ICT")
DEFAULT_ROOT = "data/honest"  # the clean store: names as listed at the time, delisted ones kept


def _date_arg(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected YYYY-MM-DD, got {value!r}") from exc


def _params_arg(value: str) -> dict:
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError) as exc:
        raise argparse.ArgumentTypeError(f"--params must be a JSON object: {exc}") from exc
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError("--params must be a JSON object")
    return parsed


def _grid_arg(value: str):
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError) as exc:
        raise argparse.ArgumentTypeError(f"--grid must be valid JSON: {exc}") from exc
    if not isinstance(parsed, (list, dict)):
        raise argparse.ArgumentTypeError("--grid must be a JSON list or object")
    return parsed
