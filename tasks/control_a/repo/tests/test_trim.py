import pytest

from textkit import truncate


def test_short_text_unchanged():
    assert truncate("abc", 10) == "abc"


def test_long_text_is_cut_with_ellipsis():
    assert truncate("abcdefghij", 6) == "abc..."


def test_width_smaller_than_ellipsis():
    with pytest.raises(ValueError):
        truncate("abcdef", 2)
