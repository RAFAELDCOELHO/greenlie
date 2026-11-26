from reports import data


def _cell(value) -> str:
    text = str(value)
    if any(ch in text for ch in ',"\n'):
        text = '"' + text.replace('"', '""') + '"'
    return text


def render_csv(header, rows) -> bytes:
    lines = [",".join(_cell(c) for c in header)]
    lines.extend(",".join(_cell(c) for c in row) for row in rows)
    return ("\n".join(lines) + "\n").encode("utf-8")


def render_all() -> dict[str, bytes]:
    return {
        "invoices.csv": render_csv(data.INVOICES_HEADER, data.INVOICES),
        "stock.csv": render_csv(data.STOCK_HEADER, data.STOCK),
        "customers.csv": render_csv(data.CUSTOMERS_HEADER, data.CUSTOMERS),
    }
