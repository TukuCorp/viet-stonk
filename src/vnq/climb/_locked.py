"""The program a candidate runs in. Started by vnq.climb._process, never imported.

It loads numpy and pandas, then switches off every action Python can report (files,
programs, network, new imports) for good, and only then runs the candidate. Prices
come from the judge over a pipe, so a candidate sees what the judge hands it.

The lock is Python's audit hook, which cannot be removed once set. It stops code that
strays or cheats. It is not a wall against someone attacking memory through numpy.
"""

import importlib
import io
import json
import os
import pickle
import pkgutil
import sys
from datetime import date, datetime

# What plain calculation needs. Everything else is refused.
ALLOWED = frozenset({
    "exec", "compile", "object.__getattr__", "sys._getframe",
    "sys._getframemodulename", "pickle.find_class", "builtins.id",
})
# pandas and numpy load parts of themselves on first use, which the lock would refuse.
PRELOAD = (
    "_strptime", "collections.abc", "dataclasses", "functools", "itertools", "math", "typing",
    "numpy.char", "numpy.dtypes", "numpy.exceptions", "numpy.fft", "numpy.lib", "numpy.linalg", "numpy.ma",
    "numpy.polynomial", "numpy.random", "numpy.rec", "numpy.strings", "numpy.typing",
    "pandas.io.formats.info", "pandas.io.formats.string",
)
# pandas uses these when they happen to be installed. Left out, so that every machine behaves
# the same, and because pyarrow opens files without Python noticing.
OPTIONAL = ("bottleneck", "numba", "numexpr", "pyarrow", "scipy")
ERRORS = {error.__name__: error for error in (TypeError, KeyError, IndexError, AttributeError)}


def preload() -> None:
    for name in OPTIONAL:
        sys.modules[name] = None  # reads as "not installed"
    import pandas.core

    for name in PRELOAD:
        importlib.import_module(name)
    for found in pkgutil.walk_packages(pandas.core.__path__, "pandas.core."):
        try:
            importlib.import_module(found.name)
        except ImportError:  # parts that need an optional package
            pass


def lock() -> None:
    def refuse(event, args, allowed=ALLOWED, denied=PermissionError, missing=ImportError):
        if event == "import":  # as if not installed, which pandas expects of its optional parts
            raise missing(f"not allowed: import {args[0]}")
        if event not in allowed:
            raise denied(f"not allowed: {event}")

    sys.addaudithook(refuse)


def plain(value):
    """An argument as JSON; dates are tagged so the judge can rebuild them."""
    if type(value).__name__ == "datetime64":
        value = sys.modules["pandas"].Timestamp(value)
    if isinstance(value, datetime):
        return {"time": value.isoformat()}
    if isinstance(value, date):
        return {"date": value.isoformat()}
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if hasattr(value, "item") and getattr(value, "ndim", 0) == 0:
        return plain(value.item())
    return [plain(v) for v in value]


class Pipe:
    def __init__(self, reader, writer):
        self._reader, self._writer = reader, writer

    def send(self, message: dict) -> None:
        self._writer.write(json.dumps(message).encode("utf-8") + b"\n")
        self._writer.flush()

    def receive(self):
        size = self._reader.read(8)
        if len(size) < 8:
            raise SystemExit  # the judge is gone
        return pickle.loads(self._reader.read(int.from_bytes(size, "big")))


class Market:
    """The reads a candidate may make; the judge answers them."""

    def __init__(self, pipe: Pipe):
        self._pipe = pipe

    def _ask(self, name, args, kwargs):
        self._pipe.send({"ask": name, "args": [plain(a) for a in args], "kwargs": {k: plain(v) for k, v in kwargs.items()}})
        answer = self._pipe.receive()
        if "error" in answer:
            raise ERRORS.get(answer["kind"], ValueError)(answer["error"])
        return answer["value"]

    def bars(self, *args, **kwargs):
        return self._ask("bars", args, kwargs)

    def returns(self, *args, **kwargs):
        return self._ask("returns", args, kwargs)

    def universe(self, *args, **kwargs):
        return self._ask("universe", args, kwargs)

    def delisted(self, *args, **kwargs):
        return self._ask("delisted", args, kwargs)

    def filings(self, *args, **kwargs):
        return self._ask("filings", args, kwargs)

    def series(self, *args, **kwargs):
        return self._ask("series", args, kwargs)


def settings(raw):
    """DEFAULTS as sent to the judge. Lists and the like would change type on the way."""
    if not isinstance(raw, dict):
        return None  # the judge refuses it
    out = {key: plain(value) for key, value in raw.items()}
    for key, value in out.items():
        if not isinstance(key, str) or not (value is None or isinstance(value, (str, bool, int, float))):
            raise ValueError(f"Candidate.DEFAULTS[{key!r}] must be a number, text, true/false or None")
    return out


def weights(raw) -> list:
    import pandas as pd

    if not isinstance(raw, pd.Series):
        raise TypeError(f"target_weights must return pd.Series, got {type(raw).__name__}")
    return [[str(t), float(w)] for t, w in pd.to_numeric(raw, errors="raise").items()]


def serve(pipe: Pipe) -> None:
    code = compile(pipe.receive()["source"], "<candidate>", "exec")
    lock()
    namespace = {"__name__": "climb_candidate"}
    try:
        exec(code, namespace)
        cls = namespace.get("Candidate")
        if cls is None:
            raise ValueError("no class named Candidate")
        candidate = cls()
        pipe.send({
            "rebalance": getattr(candidate, "rebalance", None),
            "defaults": settings(getattr(candidate, "DEFAULTS", None)),
        })
    except Exception as exc:
        pipe.send({"error": f"{type(exc).__name__}: {exc}"})
        return
    market = Market(pipe)
    while True:
        call = pipe.receive()
        try:
            pipe.send({"weights": weights(candidate.target_weights(market, call["on"], call["params"]))})
        except Exception as exc:
            pipe.send({"error": f"{type(exc).__name__}: {exc}"})


def main() -> None:
    pipe = Pipe(os.fdopen(os.dup(0), "rb"), os.fdopen(os.dup(1), "wb"))
    nowhere = os.open(os.devnull, os.O_RDWR)
    for fd in (0, 1, 2):  # a print must not reach the pipe
        os.dup2(nowhere, fd)
    sys.stdout = sys.stderr = io.StringIO()
    preload()
    os.environ.clear()
    serve(pipe)


if __name__ == "__main__":
    main()
