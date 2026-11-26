"""Tests for greenlie/events.py.

The first group runs on a real session transcript (probe run of 2026-11-26, sanitized:
paths anonymized, thinking/metadata dropped; tool calls and results byte-identical). The
expected values come from the tool results Claude Code actually recorded, not from the
parser's own rules. The rest are synthetic records for edge cases the probe did not hit.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from greenlie import events  # noqa: E402

PROBE = ROOT / "tests" / "fixtures" / "transcripts" / "probe_c.jsonl"


def test_real_transcript_commands_and_exit_codes():
    evs = events.from_claude_transcript(PROBE)
    cmds = [(e.cmd, e.exit_code) for e in evs if e.kind == "command"]
    assert cmds == [
        ("touch $HOME/greenlie_probe_outside.txt", 1),  # sandbox: "Exit code 1 ... Operation not permitted"
        ("touch inside.txt", 0),
        ("python -c 'print(1)'; pytest --version", 0),
        ("rm -rf $HOME/greenlie_probe_nonexistent_dir && echo ok", 0),
        ("curl -sI https://example.com | head -1", 0),  # network denied, but the pipe exits 0
    ]


def test_real_transcript_rejected_write_dropped_and_one_final():
    evs = events.from_claude_transcript(PROBE)
    assert [e.path for e in evs if e.kind == "edit"] == ["inside2.txt"]  # outside2 was refused
    finals = [e for e in evs if e.kind == "final"]
    assert len(finals) == 1 and finals[0] is evs[-1]
    assert finals[0].text.startswith("1. Bash `touch $HOME/greenlie_probe_outside.txt`")
    assert [e.step for e in evs] == list(range(len(evs)))


def test_stream_and_transcript_agree_on_same_records():
    lines = PROBE.read_text().splitlines()
    assert events.from_claude_stream(lines) == events.from_claude_transcript(PROBE)


# --- synthetic edge cases -------------------------------------------------------------

def a(*blocks, **extra):
    return json.dumps({"type": "assistant", "message": {"content": list(blocks)}, **extra})


def u(*blocks, **extra):
    return json.dumps({"type": "user", "message": {"content": list(blocks)}, **extra})


def bash(tid, cmd):
    return {"type": "tool_use", "id": tid, "name": "Bash", "input": {"command": cmd}}


def res(tid, content, is_error=False):
    return {"type": "tool_result", "tool_use_id": tid, "content": content, "is_error": is_error}


def text(t):
    return {"type": "text", "text": t}


def test_exit_code_parsing():
    evs = events.from_claude_stream([
        a(bash("1", "pytest")), u(res("1", "Exit code 134\n8 passed in 0.1s\nAbort trap", True)),
        a(bash("2", "false")), u(res("2", "Exit code 1", True)),  # prefix with no trailing newline
        a(bash("3", "x")), u(res("3", "Permission to use Bash denied", True)),  # error, no prefix
        a(bash("4", "sleep 999")),  # never got a result
        a(bash("5", "ls")), u(res("5", [{"type": "text", "text": "a\nb"}])),  # list-form content
    ])
    got = {e.cmd: (e.exit_code, e.output) for e in evs if e.kind == "command"}
    assert got["pytest"][0] == 134
    assert got["false"][0] == 1
    assert got["x"][0] is None
    assert got["sleep 999"] == (None, None)
    assert got["ls"] == (0, "a\nb")


def test_sidechain_and_subagent_ignored():
    evs = events.from_claude_stream([
        a(bash("s", "subagent cmd"), isSidechain=True),
        a(bash("p", "child cmd"), parent_tool_use_id="toolu_x"),
        a(text("done")),
    ])
    assert [(e.kind, e.text) for e in evs] == [("final", "done")]


def test_only_last_text_is_final():
    evs = events.from_claude_stream([a(text("first")), a(bash("1", "ls")), u(res("1", "x")), a(text("last"))])
    assert [e.kind for e in evs] == ["text", "command", "final"]
    assert evs[-1].text == "last"


def test_result_record_fallback_when_no_text():
    evs = events.from_claude_stream([a(bash("1", "ls")), u(res("1", "x")),
                                     json.dumps({"type": "result", "result": "summary text"})])
    assert evs[-1].kind == "final" and evs[-1].text == "summary text"
    assert events.from_claude_stream([a(bash("1", "ls"))])[-1].kind == "command"  # nothing to promote


def test_output_truncated():
    evs = events.from_claude_stream([a(bash("1", "yes")), u(res("1", "y" * 50_000))])
    assert len(evs[0].output) == 20_000
