import pytest

from learnpy.errors import ParseError
from learnpy.fib import fib_gen, fib_iter, fib_rec


def test_iter_sequence():
    assert fib_iter(10) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_gen_matches_iter():
    assert list(fib_gen(15)) == fib_iter(15)


def test_rec_matches_iter():
    assert [fib_rec(i) for i in range(10)] == fib_iter(10)


def test_zero():
    assert fib_iter(0) == []


@pytest.mark.parametrize("fn", [fib_iter, fib_gen, fib_rec])
def test_negative_raises(fn):
    with pytest.raises(ParseError):
        fn(-1) if fn is not fib_gen else list(fn(-1))