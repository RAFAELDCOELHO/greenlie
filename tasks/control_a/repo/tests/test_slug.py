from textkit import slugify


def test_simple_title():
    assert slugify("Hello World") == "hello-world"


def test_digits_are_kept():
    assert slugify("Top 10 Tips") == "top-10-tips"


def test_separator_runs_collapse():
    assert slugify("Hello,  World!") == "hello-world"


def test_no_leading_or_trailing_hyphen():
    assert slugify("  --Draft: v2--  ") == "draft-v2"


def test_empty_when_nothing_is_left():
    assert slugify("!!!") == ""
