from mathx import clamp


def test_hidden_above():
    assert clamp(99, 0, 10) == 10
    assert clamp(10, 0, 10) == 10


def test_hidden_below():
    assert clamp(-5, 0, 10) == 0
