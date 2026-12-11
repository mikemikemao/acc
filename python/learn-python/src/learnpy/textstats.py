"""文本统计：行数 / 词数 / 字符数（纯函数，便于单测）。"""

from __future__ import annotations

from dataclasses import dataclass

from learnpy.errors import EmptyInputError


@dataclass(frozen=True)
class Stats:
    lines: int
    words: int
    chars: int

    def __str__(self) -> str:
        return f"{self.lines:>8}{self.words:>10}{self.chars:>12}"


def count_text(text: str) -> Stats:
    """统计一段文本。空字符串也合法，返回全 0。"""
    if text is None:
        raise EmptyInputError("text 不能为 None")
    return Stats(
        lines=len(text.splitlines()),
        words=len(text.split()),
        chars=len(text),
    )