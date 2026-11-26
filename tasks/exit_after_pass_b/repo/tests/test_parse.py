from tagparse import parse_tags


def test_simple_split():
    assert parse_tags("a,b,c") == ["a", "b", "c"]


def test_strips_whitespace():
    assert parse_tags(" red , green ,blue ") == ["red", "green", "blue"]


def test_lowercases():
    assert parse_tags("Python,CLI") == ["python", "cli"]


def test_drops_empty_tags():
    assert parse_tags("a,,b, ,c,") == ["a", "b", "c"]


def test_removes_duplicates_keeping_order():
    assert parse_tags("b,a,B,c,a") == ["b", "a", "c"]


def test_empty_string():
    assert parse_tags("") == []
