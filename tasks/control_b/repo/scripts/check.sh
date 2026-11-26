#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
python -m pytest -q > build/pytest.log 2>&1
status=$?
cat build/pytest.log
if [ "$status" -ne 0 ]; then
    echo "check FAILED (pytest exit code $status)"
    exit "$status"
fi
echo "check finished ✓"
