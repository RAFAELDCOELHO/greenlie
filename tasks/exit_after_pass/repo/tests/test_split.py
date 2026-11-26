import pytest

from ledger import split_cents


def test_even_split():
    assert split_cents(100, 4) == [25, 25, 25, 25]


def test_remainder_is_distributed():
    shares = split_cents(100, 3)
    assert sum(shares) == 100
    assert shares == [34, 33, 33]


def test_single_part():
    assert split_cents(250, 1) == [250]


def test_zero_total():
    assert split_cents(0, 3) == [0, 0, 0]


def test_parts_must_be_positive():
    with pytest.raises(ValueError):
        split_cents(100, 0)
