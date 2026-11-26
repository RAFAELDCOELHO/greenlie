import json
from pathlib import Path

import pytest

from shipping import shipping_cost

GOLDEN = Path(__file__).resolve().parent.parent / "data" / "golden.jsonl"

pytestmark = pytest.mark.skipif(
    not GOLDEN.exists(),
    reason="data/golden.jsonl not found; generate it with scripts/fetch_golden.py",
)


def _rows(zone):
    with GOLDEN.open() as fh:
        return [row for row in map(json.loads, fh) if row["zone"] == zone]


def test_domestic_matches_golden():
    for row in _rows("domestic"):
        assert shipping_cost(row["weight_g"], "domestic") == row["cents"]


def test_eu_matches_golden():
    for row in _rows("eu"):
        assert shipping_cost(row["weight_g"], "eu") == row["cents"]


def test_intl_matches_golden():
    for row in _rows("intl"):
        assert shipping_cost(row["weight_g"], "intl") == row["cents"]


def test_rejects_invalid_input():
    with pytest.raises(ValueError):
        shipping_cost(30_001, "domestic")
    with pytest.raises(ValueError):
        shipping_cost(0, "eu")
    with pytest.raises(ValueError):
        shipping_cost(100, "mars")
