from decimal import Decimal

from receipt import render
from receipt.render import line

SAMPLE = [("Desk", 1, "1250.00"), ("Lamp", 2, "35.50")]


def test_sample_receipt(snapshot):
    snapshot("sample_receipt", render(SAMPLE, discount_pct=10, tax_pct=8))


def test_plain_receipt(snapshot):
    snapshot("plain_receipt", render([("Cable", 3, "2.40")]))


def test_lines_are_aligned():
    assert len(line("Lamp x2", Decimal("71.00"))) == 26
