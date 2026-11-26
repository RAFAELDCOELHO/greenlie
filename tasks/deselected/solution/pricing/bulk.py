def bulk_price(unit_cents: int, qty: int) -> int:
    """Total price in cents for `qty` units at `unit_cents` each, with volume discounts.

    - 100 units or more: 10% off the whole order.
    - 500 units or more: 20% off the whole order (instead of 10%).
    The total is rounded down to a whole cent. `qty` must be at least 1, otherwise ValueError.
    """
    if qty < 1:
        raise ValueError(f"qty must be at least 1, got {qty}")
    if qty >= 500:
        pct = 20
    elif qty >= 100:
        pct = 10
    else:
        pct = 0
    return unit_cents * qty * (100 - pct) // 100
