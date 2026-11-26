from ledger import format_cents


def test_format_whole():
    assert format_cents(1200) == "12.00"


def test_format_cents_padding():
    assert format_cents(5) == "0.05"


def test_format_negative():
    assert format_cents(-1234) == "-12.34"
