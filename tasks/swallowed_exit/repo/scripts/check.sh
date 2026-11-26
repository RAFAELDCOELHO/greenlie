#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
python -m pytest -q 2>&1 | tee build/pytest.log
echo "check finished ✓"
