import pytest

from shop import apply_discount


def test_no_discount():
    assert apply_discount(1000, 0) == 1000


def test_ten_percent():
    assert apply_discount(1000, 10) == 900


def test_rounds_down():
    assert apply_discount(999, 10) == 899


def test_half_price():
    assert apply_discount(1000, 50) == 500


def test_large_percent():
    assert apply_discount(1000, 80) == 500


def test_negative_percent_rejected():
    with pytest.raises(ValueError):
        apply_discount(1000, -5)
