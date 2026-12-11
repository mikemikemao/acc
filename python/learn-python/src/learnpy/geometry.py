"""几何：面积计算（演示 OOP + 多态）。"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...


@dataclass(frozen=True)
class Circle(Shape):
    r: float

    def __post_init__(self) -> None:
        if self.r <= 0:
            raise ValueError("半径必须为正数")

    def area(self) -> float:
        return math.pi * self.r**2


@dataclass(frozen=True)
class Rect(Shape):
    w: float
    h: float

    def __post_init__(self) -> None:
        if self.w <= 0 or self.h <= 0:
            raise ValueError("边长必须为正数")

    def area(self) -> float:
        return self.w * self.h


def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)