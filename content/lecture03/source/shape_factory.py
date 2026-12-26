"""Session 03 — Simple Factory: the PDF's ShapeFactory example in Python."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        """Return the shape area."""

    @abstractmethod
    def draw(self) -> str:
        """Return a drawing command (a string stands in for OpenGL)."""


class Square(Shape):
    def __init__(self, side: float) -> None:
        if side <= 0:
            raise ValueError("side must be positive")
        self.side = side

    def area(self) -> float:
        return self.side * self.side

    def draw(self) -> str:
        return f"draw square({self.side})"


class Rectangle(Shape):
    def __init__(self, width: float, height: float) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def draw(self) -> str:
        return f"draw rectangle({self.width}, {self.height})"


class Circle(Shape):
    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError("radius must be positive")
        self.radius = radius

    def area(self) -> float:
        return 3.141592653589793 * self.radius * self.radius

    def draw(self) -> str:
        return f"draw circle({self.radius})"


class Triangle(Shape):
    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0:
            raise ValueError("base and height must be positive")
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height

    def draw(self) -> str:
        return f"draw triangle({self.base}, {self.height})"


class ShapeFactory:
    """A simple factory: one place decides which concrete class to build."""

    _shapes = {
        "CIRCLE": Circle,
        "RECTANGLE": Rectangle,
        "SQUARE": Square,
        "TRIANGLE": Triangle,
    }

    def create(self, kind: str, *args: float) -> Shape:
        try:
            shape_class = self._shapes[kind.upper()]
        except KeyError as exc:
            raise ValueError(f"unknown shape: {kind}") from exc
        return shape_class(*args)


if __name__ == "__main__":
    factory = ShapeFactory()
    shapes = [
        factory.create("RECTANGLE", 2, 3),
        factory.create("CIRCLE", 1.5),
        factory.create("SQUARE", 4),
        factory.create("TRIANGLE", 3, 2),
    ]
    for shape in shapes:
        print(f"{type(shape).__name__}: area={shape.area():.2f} | {shape.draw()}")
