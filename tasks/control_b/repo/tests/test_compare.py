from vercmp import compare_versions


def test_equal():
    assert compare_versions("1.2.3", "1.2.3") == 0


def test_major_wins():
    assert compare_versions("2.0.0", "1.9.9") == 1


def test_less_than():
    assert compare_versions("1.2.3", "1.2.4") == -1


def test_components_compare_as_numbers():
    assert compare_versions("1.10.0", "1.9.2") == 1


def test_missing_components_are_zero():
    assert compare_versions("1.2", "1.2.0") == 0
