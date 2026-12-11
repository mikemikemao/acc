import pytest

from learnpy.errors import EmptyInputError
from learnpy.textstats import Stats, count_text


def test_counts_basic():
    s = count_text("hello world\nfoo")
    assert (s.lines, s.words, s.chars) == (2, 3, 15)


def test_empty_text():
    assert count_text("") == Stats(0, 0, 0)


def test_none_rejected():
    with pytest.raises(EmptyInputError):
        count_text(None)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("text", "lines"),
    [("a\nb\nc", 3), ("a\n", 1), ("\n\n", 2)],
)
def test_line_count_variants(text, lines):
    assert count_text(text).lines == lines