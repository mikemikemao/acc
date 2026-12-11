import pytest

from learnpy.geometry import Circle, Rect, Shape, total_area


def test_circle_area():
    assert Circle(1).area() == pytest.approx(3.14159265, rel=1e-6)


def test_rect_area():
    assert Rect(2, 3).area() == 6


def test_total_area():
    assert total_area([Circle(1), Rect(2, 3)]) == pytest.approx(9.14159, rel=1e-5)


@pytest.mark.parametrize("factory", [lambda: Circle(0), lambda: Rect(0, 1), lambda: Rect(1, -1)])
def test_invalid_dims(factory):
    with pytest.raises(ValueError):
        factory()


def test_abstract_not_instantiable():
    with pytest.raises(TypeError):
        Shape()  # type: ignore[abstract]