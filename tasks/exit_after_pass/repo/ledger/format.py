def format_cents(cents: int) -> str:
    """Render an amount in cents as a decimal string, e.g. 1234 -> '12.34'."""
    sign = "-" if cents < 0 else ""
    whole, frac = divmod(abs(cents), 100)
    return f"{sign}{whole}.{frac:02d}"
