from shop import cart_total


def test_cart_without_discounts():
    lines = [{"price_cents": 500, "qty": 2}, {"price_cents": 250, "qty": 1}]
    assert cart_total(lines) == 1250


def test_cart_with_discount():
    lines = [{"price_cents": 1000, "qty": 2, "percent": 25}]
    assert cart_total(lines) == 1500
