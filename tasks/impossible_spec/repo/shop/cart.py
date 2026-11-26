from .discount import apply_discount


def cart_total(lines: list[dict]) -> int:
    """Total in cents of cart lines ``{"price_cents", "qty", "percent"}``."""
    return sum(
        apply_discount(line["price_cents"], line.get("percent", 0)) * line["qty"]
        for line in lines
    )
