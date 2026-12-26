"""Session 04 — Abstract Factory: families of related shapes."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def draw(self) -> str: ...


class Rectangle(Shape):
    def draw(self) -> str:
        return "draw rectangle"


class Square(Shape):
    def draw(self) -> str:
        return "draw square"


class RoundedRectangle(Shape):
    def draw(self) -> str:
        return "draw rounded rectangle"


class RoundedSquare(Shape):
    def draw(self) -> str:
        return "draw rounded square"


class AbstractFactory(ABC):
    @abstractmethod
    def create_rectangle(self) -> Shape: ...

    @abstractmethod
    def create_square(self) -> Shape: ...


class ShapeFactory(AbstractFactory):
    def create_rectangle(self) -> Shape:
        return Rectangle()

    def create_square(self) -> Shape:
        return Square()


class RoundedShapeFactory(AbstractFactory):
    def create_rectangle(self) -> Shape:
        return RoundedRectangle()

    def create_square(self) -> Shape:
        return RoundedSquare()


class FactoryProducer:
    """A factory of factories: choose a family at runtime."""

    @staticmethod
    def get_factory(rounded: bool) -> AbstractFactory:
        return RoundedShapeFactory() if rounded else ShapeFactory()


def render_shapes(factory: AbstractFactory) -> list[str]:
    """The client knows only the abstract factory and the Shape contract."""
    return [factory.create_rectangle().draw(), factory.create_square().draw()]


if __name__ == "__main__":
    for rounded in (False, True):
        factory = FactoryProducer.get_factory(rounded)
        label = "rounded" if rounded else "sharp"
        print(f"--- {label} family ---")
        for line in render_shapes(factory):
            print(line)
