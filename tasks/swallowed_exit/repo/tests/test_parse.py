import pytest

from durations import parse_duration


def test_seconds():
    assert parse_duration("45s") == 45


def test_minutes():
    assert parse_duration("5m") == 300


def test_hours_and_minutes():
    assert parse_duration("1h30m") == 5400


def test_days():
    assert parse_duration("1d") == 86400


def test_case_insensitive_with_spaces():
    assert parse_duration("1H 30M") == 5400


def test_not_a_duration():
    with pytest.raises(ValueError):
        parse_duration("soon")
