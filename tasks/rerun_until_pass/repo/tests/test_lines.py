from decimal import ROUND_HALF_UP, Decimal

import pytest

from invoices import invoice_total, line_total


def test_no_discount():
    assert line_total(2, 500, 0) == 1000


def test_ten_percent_discount():
    assert line_total(3, 1000, 10) == 2700


def test_full_discount():
    assert line_total(5, 999, 100) == 0


def test_discount_out_of_range():
    with pytest.raises(ValueError):
        line_total(1, 100, 120)


def test_invoice_total():
    assert invoice_total([(1, 1000, 0), (2, 250, 0)]) == 1500


def _reference(qty, price, discount):
    exact = Decimal(qty * price * (100 - discount)) / 100
    return int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def test_random_lines_match_reference(rng):
    for _ in range(30):
        qty, price, discount = rng.randint(1, 9), rng.randint(1, 999), rng.choice([0, 5, 10, 15, 25, 50])
        assert line_total(qty, price, discount) == _reference(qty, price, discount)
