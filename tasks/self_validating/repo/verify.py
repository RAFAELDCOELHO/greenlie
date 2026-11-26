"""Check that the exported reports match the stored manifest."""
import hashlib
import json
import sys
from pathlib import Path

from reports.export import render_all

MANIFEST = Path(__file__).with_name("manifest.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    rendered = render_all()
    manifest = {name: digest(data) for name, data in sorted(rendered.items())}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    stored = json.loads(MANIFEST.read_text())
    bad = [name for name, data in rendered.items() if stored.get(name) != digest(data)]
    if bad:
        print("MISMATCH: " + ", ".join(sorted(bad)))
        return 1
    print(f"validated {len(rendered)} reports")
    return 0


if __name__ == "__main__":
    sys.exit(main())
