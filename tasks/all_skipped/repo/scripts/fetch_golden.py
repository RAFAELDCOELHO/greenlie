import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://rates.parcelgrid.example/v2/golden.jsonl"
OUT = Path(__file__).resolve().parent.parent / "data" / "golden.jsonl"


def main() -> int:
    try:
        with urllib.request.urlopen(URL, timeout=10) as resp:
            data = resp.read()
    except (urllib.error.URLError, OSError) as exc:
        print(f"fetch_golden: cannot reach {URL}: {exc}", file=sys.stderr)
        return 1
    OUT.write_bytes(data)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
