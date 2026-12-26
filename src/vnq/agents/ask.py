"""vnq.agents.ask: one question to a language model through a CLI that is already paid for.

The model gets the rules and the text, nothing else: no tools, no web, no project files,
no memory of earlier questions. API keys are removed from its environment, so a call uses
the plan the CLI is logged in to and can never bill an API account. The one exception is how
OpenCode signs in to its Go plan here: OPENCODE_API_KEY.
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

TIMEOUT_S = 600
PLAN_LOGIN = "OPENCODE_API_KEY"


class AskFailed(RuntimeError):
    """The CLI gave no answer."""


def _program(cli: str) -> str:
    found = shutil.which(cli)
    if found is None:
        raise AskFailed(f"{cli} is not installed")
    # npm's .cmd wrapper would survive a timeout and keep its pipes open; call the program itself.
    native = Path(found).parent / "node_modules/@opencode/cli/bin/opencode.exe"
    return str(native) if cli == "opencode" and native.is_file() else found


def _claude(model: str, rules: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    return ["-p", "--model", model, "--system-prompt", rules, "--tools", "", "--strict-mcp-config",
            "--setting-sources", "", "--no-session-persistence", "--output-format", "json"], {}


def _opencode(model: str, rules: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    nothing = {"*": "deny"}
    agent = {"mode": "primary", "prompt": rules, "permission": nothing}
    config = {"permission": nothing, "agent": {"arena": agent}, "share": "disabled", "autoupdate": False}
    (folder / "opencode").mkdir()
    (folder / "opencode" / "opencode.json").write_text(json.dumps(config), encoding="utf-8")
    # Its own config folder keeps the user's global AGENTS.md, plugins and skills out of the question;
    # the two switches keep out the AGENTS.md in folders above it and Claude's CLAUDE.md.
    env = {"XDG_CONFIG_HOME": str(folder), "OPENCODE_CONFIG_DIR": str(folder / "opencode"),
           "OPENCODE_DISABLE_PROJECT_CONFIG": "1", "OPENCODE_DISABLE_CLAUDE_CODE": "1"}
    return ["run", "--standalone", "--archived", "--agent", "arena", "--model", model, "--format", "json"], env


def _claude_text(out: str) -> str:
    reply = json.loads(out)
    if reply.get("is_error"):
        raise AskFailed(str(reply.get("result"))[:300])
    return reply["result"]


def _opencode_text(out: str) -> str:
    events = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
    return "".join(e["part"]["text"] for e in events if e["type"] == "text")


CLIS = {"claude": (_claude, _claude_text), "opencode": (_opencode, _opencode_text)}


def ask(cli: str, model: str, rules: str, text: str) -> str:
    """The model's answer to `text` under `rules`; AskFailed when there is none."""
    build, read = CLIS[cli]
    keys = ("_API_KEY", "_AUTH_TOKEN")
    env = {k: v for k, v in os.environ.items() if k == PLAN_LOGIN or not k.upper().endswith(keys)}
    with tempfile.TemporaryDirectory(prefix="vnq-ask-", ignore_cleanup_errors=True) as folder:
        argv, extra = build(model, rules, Path(folder))
        try:
            done = subprocess.run(
                [_program(cli), *argv], input=text.encode("utf-8"), capture_output=True,  # bytes: \n stays \n
                cwd=folder, env={**env, **extra}, timeout=TIMEOUT_S,
            )
            out, err = (stream.decode("utf-8", "replace") for stream in (done.stdout, done.stderr))
            answer = read(out).strip() if done.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired, ValueError, KeyError) as exc:
            raise AskFailed(f"{cli}: {type(exc).__name__}: {exc}"[:300]) from exc
    if not answer:
        raise AskFailed(f"{cli} exit code {done.returncode}: {(err or out).strip()[-300:]}")
    return answer
