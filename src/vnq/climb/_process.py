"""Runs one candidate in its own locked process (see _locked.py) and talks to it.

Only JSON comes back from the process, never a pickle: unpickling runs code.
"""

import json
import os
import pickle
import subprocess
import sys
import threading
import weakref
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

ANSWER_SECONDS = 120  # for one set of weights; try 37 needs well under one
READS = frozenset({"bars", "returns", "universe", "delisted", "filings", "series"})
# Enough to start Python and find a per-user pandas; no keys, no tokens.
_ENV = ("SYSTEMROOT", "APPDATA", "USERPROFILE", "HOME")


class Rejected(ValueError):
    """The candidate broke a rule; nothing was simulated."""


def _rebuild(value: Any) -> Any:
    if isinstance(value, dict):
        return date.fromisoformat(value["date"]) if "date" in value else pd.Timestamp(value["time"])
    return [_rebuild(v) for v in value] if isinstance(value, list) else value


def _stop(process: subprocess.Popen) -> None:
    process.kill()
    process.wait()
    for stream in (process.stdin, process.stdout):
        try:
            stream.close()
        except OSError:  # unsent bytes for a process that is gone
            pass


class LockedCandidate:
    """Looks like a strategy; every calculation happens in the other process."""

    def __init__(self, source: str, name: str):
        self.name = name
        self.process = subprocess.Popen(
            [sys.executable, "-P", str(Path(__file__).with_name("_locked.py"))],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            env={k: os.environ[k] for k in _ENV if k in os.environ},
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        weakref.finalize(self, _stop, self.process)
        hello = self._exchange({"source": source}, None)
        if "error" in hello:
            raise Rejected(hello["error"])
        self.rebalance, self.DEFAULTS = hello.get("rebalance"), hello.get("defaults")

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        answer = self._exchange({"on": on, "params": dict(params)}, market)
        if "error" in answer:
            raise ValueError(f"candidate failed on {on}: {answer['error']}")
        pairs = answer["weights"]
        return pd.Series([float(w) for _, w in pairs], index=[str(t) for t, _ in pairs], dtype=float)

    def _exchange(self, message: dict, market) -> dict:
        """Send one request and answer the candidate's reads until its reply arrives."""
        late, process = threading.Event(), self.process  # not self: the timer must not keep it alive

        def give_up() -> None:
            late.set()
            process.kill()

        timer = threading.Timer(ANSWER_SECONDS, give_up)
        timer.daemon = True
        timer.start()
        try:
            self._send(message)
            while True:
                line = self.process.stdout.readline()
                if not line:
                    raise EOFError
                reply = json.loads(line)
                if "ask" not in reply:
                    return reply
                self._send(self._read(market, reply))
        except (OSError, EOFError) as exc:
            why = f"no answer within {ANSWER_SECONDS} seconds" if late.is_set() else "its process ended"
            raise ValueError(f"candidate stopped: {why}") from exc
        except BaseException:
            process.kill()  # half a conversation: a later call must not read this one's answer
            process.wait()  # kill returns before the process is gone
            raise
        finally:
            timer.cancel()

    def _send(self, message: dict) -> None:
        body = pickle.dumps(message)
        self.process.stdin.write(len(body).to_bytes(8, "big") + body)
        self.process.stdin.flush()

    @staticmethod
    def _read(market, ask: dict) -> dict:
        if market is None or ask["ask"] not in READS:
            return {"kind": "ValueError", "error": f"not allowed: market.{ask['ask']}"}
        try:
            args = [_rebuild(a) for a in ask["args"]]
            kwargs = {k: _rebuild(v) for k, v in ask["kwargs"].items()}
            return {"value": getattr(market, ask["ask"])(*args, **kwargs)}
        except Exception as exc:  # the candidate's own mistake: let it see it
            return {"kind": type(exc).__name__, "error": f"{type(exc).__name__}: {exc}"}
