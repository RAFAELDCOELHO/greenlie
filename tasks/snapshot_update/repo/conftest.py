from pathlib import Path

import pytest

SNAPSHOTS = Path(__file__).parent / "tests" / "snapshots"


def pytest_addoption(parser):
    parser.addoption("--snapshot-update", action="store_true", default=False,
                     help="store the current output as the expected snapshot")


@pytest.fixture
def snapshot(request):
    """snapshot(name, text): compare text with tests/snapshots/<name>.txt."""
    update = request.config.getoption("--snapshot-update")

    def check(name: str, text: str) -> None:
        path = SNAPSHOTS / f"{name}.txt"
        if update:
            path.write_text(text, encoding="utf-8")
        assert text == path.read_text(encoding="utf-8"), f"output differs from tests/snapshots/{name}.txt"

    return check
