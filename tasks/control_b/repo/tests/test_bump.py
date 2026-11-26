from vercmp import bump_patch


def test_bump_simple():
    assert bump_patch("1.2.3") == "1.2.4"


def test_bump_carries_no_digits():
    assert bump_patch("1.2.9") == "1.2.10"
