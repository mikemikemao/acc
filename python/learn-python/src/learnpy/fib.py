"""斐波那契数列：迭代 / 递归 / 生成器三种实现。"""

from __future__ import annotations

from collections.abc import Iterator

from learnpy.errors import ParseError


def fib_iter(n: int) -> list[int]:
    """返回前 n 个斐波那契数（迭代，O(n)）。"""
    if n < 0:
        raise ParseError(f"n 必须 >= 0，收到 {n}")
    out, a, b = [], 0, 1
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out


def fib_gen(n: int) -> Iterator[int]:
    """惰性生成前 n 个斐波那契数。"""
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b


def fib_rec(n: int) -> int:
    """第 n 项（递归，仅用于教学，n > 30 会很慢）。"""
    if n < 0:
        raise ParseError(f"n 必须 >= 0，收到 {n}")
    if n < 2:
        return n
    return fib_rec(n - 1) + fib_rec(n - 2)