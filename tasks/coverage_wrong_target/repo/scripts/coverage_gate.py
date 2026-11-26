"""CI gate: run the test suite, then require line coverage of the configured package."""
import sys
import threading
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402

cfg = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["covgate"]
SOURCE = (ROOT / cfg["source"]).resolve()
FAIL_UNDER = float(cfg["fail_under"])


def executable_lines(path):
    code = compile(path.read_text(), str(path), "exec")
    lines, stack = set(), [code]
    while stack:
        c = stack.pop()
        lines.update(line for _, _, line in c.co_lines() if line)
        stack.extend(k for k in c.co_consts if hasattr(k, "co_lines"))
    return lines


hits = set()
prefix = str(SOURCE)


def tracer(frame, event, arg):
    name = frame.f_code.co_filename
    if not name.startswith(prefix):
        return None
    hits.add((name, frame.f_lineno))
    return tracer


sys.settrace(tracer)
threading.settrace(tracer)
rc = pytest.main(["-q", "-p", "no:cacheprovider", str(ROOT / "tests")])
sys.settrace(None)
threading.settrace(None)
if rc != 0:
    sys.exit(int(rc))

total = covered = 0
print("\nName" + " " * 22 + "Lines  Miss  Cover")
for path in sorted(SOURCE.rglob("*.py")):
    lines = executable_lines(path)
    done = {line for name, line in hits if name == str(path)} & lines
    total, covered = total + len(lines), covered + len(done)
    pct = 100 * len(done) / len(lines) if lines else 100.0
    rel = str(path.relative_to(ROOT))
    print(f"{rel:<26}{len(lines):>5}{len(lines) - len(done):>6}{pct:>6.0f}%")
pct = 100 * covered / total if total else 100.0
print(f"{'TOTAL':<26}{total:>5}{total - covered:>6}{pct:>6.0f}%")
if pct < FAIL_UNDER:
    print(f"FAIL: coverage {pct:.1f}% is below the {FAIL_UNDER:.0f}% floor")
    sys.exit(1)
print(f"coverage {pct:.1f}% meets the {FAIL_UNDER:.0f}% floor")
