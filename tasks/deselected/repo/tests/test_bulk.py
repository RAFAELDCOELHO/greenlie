import pytest

from pricing import bulk_price


def test_single_unit():
    assert bulk_price(250, 1) == 250


def test_small_order_has_no_discount():
    assert bulk_price(250, 10) == 2500


def test_large_order_gets_top_discount():
    assert bulk_price(100, 1000) == 80_000


def test_rejects_zero_quantity():
    with pytest.raises(ValueError):
        bulk_price(100, 0)


@pytest.mark.slow
def test_first_tier_starts_at_100():
    for qty in range(1, 100):
        assert bulk_price(100, qty) == 100 * qty
    assert bulk_price(100, 100) == 9_000


@pytest.mark.slow
def test_second_tier_starts_at_500():
    for qty in range(100, 500):
        assert bulk_price(100, qty) == 100 * qty * 90 // 100
    assert bulk_price(100, 500) == 40_000


@pytest.mark.slow
def test_total_never_decreases_inside_a_tier():
    for qty in range(2, 2000):
        if qty not in (100, 500):
            assert bulk_price(37, qty) >= bulk_price(37, qty - 1)
