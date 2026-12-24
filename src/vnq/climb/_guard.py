"""Static checks on a proposed strategy: no I/O, no hindsight constants.

A language model has read about 2016-2024 Vietnam. The guard blocks the obvious
ways that knowledge could leak in: naming stocks, naming years, reading files.
"""

import ast
import re

ALLOWED_IMPORTS = {
    "collections", "dataclasses", "datetime", "functools", "itertools", "math",
    "numpy", "pandas", "typing",
}
ALLOWED_TICKERS = {"VNINDEX", "E1VFVN30"}
_BANNED_NAMES = {
    "open", "exec", "eval", "compile", "globals", "locals", "vars", "input",
    "getattr", "setattr", "delattr", "breakpoint",
}
_BANNED_ATTRS = {
    "view", "year", "isoformat", "strftime", "toordinal", "timestamp", "isocalendar",
    "load", "save", "savez", "fromfile", "tofile", "loadtxt", "savetxt", "genfromtxt", "memmap",
    "to_csv", "to_pickle", "to_parquet", "to_json", "to_sql", "to_excel", "eval", "query",
}
_TICKER = re.compile(r"^[A-Z][A-Z0-9]{2}$|^[A-Z0-9]{6,8}$")
_YEAR_IN_TEXT = re.compile(r"\b(?:19|20)\d\d-")


def violations(source: str) -> list[str]:
    """Every rule the candidate source breaks (empty list = clean)."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"syntax error: {exc}"]
    found: list[str] = []
    docstrings = {
        id(node.body[0].value)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef))
        and node.body and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
    }
    for node in ast.walk(tree):
        line = getattr(node, "lineno", 0)
        if isinstance(node, ast.Import):
            found += [f"line {line}: import {a.name}" for a in node.names
                      if a.name.split(".")[0] not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                found.append(f"line {line}: import from {node.module}")
        elif isinstance(node, ast.Name) and (node.id in _BANNED_NAMES or node.id.startswith("__")):
            found.append(f"line {line}: name {node.id}")
        elif isinstance(node, ast.Attribute):
            private = node.attr.startswith("_") and not (
                isinstance(node.value, ast.Name) and node.value.id in {"self", "cls"}
                and not node.attr.startswith("__")
            )
            if private or node.attr in _BANNED_ATTRS or node.attr.startswith("read_"):
                found.append(f"line {line}: attribute .{node.attr}")
        elif isinstance(node, ast.Constant) and id(node) not in docstrings:
            value = node.value
            if isinstance(value, str) and (
                (_TICKER.match(value) and value not in ALLOWED_TICKERS) or _YEAR_IN_TEXT.search(value)
            ):
                found.append(f"line {line}: ticker or date literal {value!r}")
            elif isinstance(value, (int, float)) and not isinstance(value, bool) and 1990 <= value <= 2100:
                found.append(f"line {line}: year-like number {value}")
    return found
