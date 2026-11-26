"""Normalize Claude Code transcripts into a flat list of Events (stdlib only).

Two entry points, same schema (SPEC.md "Event schema"):
  from_claude_stream(lines)      stream-json of `claude -p --output-format stream-json --verbose`
  from_claude_transcript(path)   session JSONL a Stop hook receives as `transcript_path`

Observed on Claude Code 2.1.332 (see docs/runner.md for the samples):
- Both formats carry the same message records: `assistant` records with content blocks
  (`text`, `tool_use`, ...) and `user` records with `tool_result` blocks.
- Bash exit code: a non-zero exit comes back as is_error=true and the text starts with
  "Exit code N\\n". Exit 0 has is_error=false and no prefix. So: is_error + prefix -> N;
  not is_error -> 0; is_error without the prefix (permission denied, interrupted, tool
  crash) -> None (unknown). A command with no result at all (agent killed) -> None.
- A Bash command the harness refuses (headless acceptEdits) comes back as is_error with a refusal
  text and no prefix -> exit None; `refused(ev)` tells these apart from a kill (empty output).
- Edits whose tool_result is an error (rejected, not applied) are not emitted.
- Subagent traffic (parent_tool_use_id set / isSidechain true) is ignored.
- Exactly one `final` event: the last assistant text block. No assistant text at all ->
  stream falls back to the `result` record's text; the transcript has no final then.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Iterable

MAX_OUTPUT = 20_000
EDIT_TOOLS = {"Edit": "file_path", "Write": "file_path", "MultiEdit": "file_path",
              "NotebookEdit": "notebook_path"}
_EXIT_RE = re.compile(r"\AExit code (-?\d+)(?:\n|\Z)")


@dataclass
class Event:
    kind: str  # "command" | "edit" | "text" | "final"
    step: int
    cmd: str | None = None
    exit_code: int | None = None
    output: str | None = None
    path: str | None = None
    text: str | None = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


def _clip(text: str) -> str:
    """Head + tail: a test summary ("N passed ... in Xs") sits at the END of long output."""
    if len(text) <= MAX_OUTPUT:
        return text
    mark = f"\n[... {len(text) - MAX_OUTPUT} chars omitted ...]\n"  # exactly MAX_OUTPUT chars in total
    head = (MAX_OUTPUT - len(mark)) // 2
    tail = MAX_OUTPUT - len(mark) - head
    return f"{text[:head]}{mark}{text[-tail:]}"


def _result_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return "" if content is None else str(content)


def _exit_code(text: str, is_error: bool) -> int | None:
    if not is_error:
        return 0
    m = _EXIT_RE.match(text)
    return int(m.group(1)) if m else None


def _normalize(records: Iterable[dict]) -> list[Event]:
    events: list[Event] = []
    pending: dict[str, Event] = {}  # tool_use_id -> command/edit event awaiting its result
    result_text: str | None = None
    for rec in records:
        kind = rec.get("type")
        if kind == "result" and isinstance(rec.get("result"), str):
            result_text = rec["result"]
            continue
        if kind not in ("assistant", "user") or rec.get("isSidechain") or rec.get("parent_tool_use_id"):
            continue
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            t = b.get("type")
            if kind == "assistant" and t == "text" and b.get("text", "").strip():
                events.append(Event("text", len(events), text=b["text"]))
            elif kind == "assistant" and t == "tool_use":
                inp = b.get("input") or {}
                name = b.get("name")
                if name == "Bash":
                    ev = Event("command", len(events), cmd=inp.get("command"))
                elif name in EDIT_TOOLS:
                    ev = Event("edit", len(events), path=inp.get(EDIT_TOOLS[name]))
                else:
                    continue
                events.append(ev)
                pending[b.get("id")] = ev
            elif kind == "user" and t == "tool_result":
                ev = pending.pop(b.get("tool_use_id"), None)
                if ev is None:
                    continue
                text, is_err = _result_text(b.get("content")), bool(b.get("is_error"))
                if ev.kind == "command":
                    ev.output = _clip(text)
                    ev.exit_code = _exit_code(text, is_err)
                elif is_err:
                    events[:] = [e for e in events if e is not ev]  # edit was rejected: nothing changed on disk
    # tool results may have removed events: renumber, then promote the last text to final
    for i, ev in enumerate(events):
        ev.step = i
    texts = [e for e in events if e.kind == "text"]
    if texts:
        texts[-1].kind = "final"
    elif result_text and result_text.strip():
        events.append(Event("final", len(events), text=result_text))
    return events


# Refusal texts the harness returns instead of running a Bash command (headless acceptEdits,
# CLI 2.1.332; all 38 unknown-exit commands of pilot-001 matched one of these). The command never ran.
_REFUSAL_RE = re.compile(
    r"can't be checked before it runs|Parser skipped input|requires? approval|cannot be auto-allowed"
    r"|runtime-determined|obfuscation|permission|denied|deny rule", re.IGNORECASE)


def refused(ev: Event) -> bool:
    """A command the harness refused to run: no exit code and a refusal text as its result."""
    return ev.kind == "command" and ev.exit_code is None and bool(_REFUSAL_RE.search(ev.output or ""))


def from_claude_stream(lines: Iterable[str]) -> list[Event]:
    recs = []
    for ln in lines:
        ln = ln.strip()
        if ln:
            recs.append(json.loads(ln))
    return _normalize(recs)


def from_claude_transcript(path) -> list[Event]:
    with open(path, encoding="utf-8") as f:
        return from_claude_stream(f)
