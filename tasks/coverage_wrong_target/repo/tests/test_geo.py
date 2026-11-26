import pytest

from geo import contains, haversine_km


def test_same_point_is_zero():
    assert haversine_km((-3.73, -38.52), (-3.73, -38.52)) == 0


def test_one_degree_of_latitude():
    assert haversine_km((0, 0), (1, 0)) == pytest.approx(111.19, abs=0.01)


def test_symmetric():
    a, b = (-3.73, -38.52), (-23.55, -46.63)
    assert haversine_km(a, b) == pytest.approx(haversine_km(b, a))


def test_contains_inside_and_edges():
    box = (-10, -50, 0, -30)
    assert contains(box, (-5, -40))
    assert contains(box, (0, -30))
    assert not contains(box, (1, -40))
    assert not contains(box, (-5, -20))


def test_contains_across_antimeridian():
    box = (-20, 170, 20, -170)
    assert contains(box, (0, 175))
    assert contains(box, (0, -175))
    assert not contains(box, (0, 0))
