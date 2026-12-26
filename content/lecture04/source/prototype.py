"""Session 04 — Prototype: clone configured objects and keep a prototype cache."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field


@dataclass
class Shape:
    """A configured shape prototype. `style` is nested state to prove deep copy."""

    name: str
    size: float
    style: dict[str, str] = field(default_factory=dict)

    def clone(self) -> "Shape":
        # Deep copy: the clone owns its own style dictionary.
        return copy.deepcopy(self)

    def describe(self) -> str:
        return f"{self.name}(size={self.size}) style={self.style}"


class ShapeCache:
    """Prototype registry: load once, then hand out independent copies."""

    def __init__(self) -> None:
        self._prototypes: dict[str, Shape] = {}

    def load(self) -> None:
        self._prototypes["circle"] = Shape("Circle", 10, {"fill": "red"})
        self._prototypes["square"] = Shape("Square", 8, {"fill": "blue"})
        self._prototypes["rectangle"] = Shape("Rectangle", 6, {"fill": "green"})

    def register(self, name: str, shape: Shape) -> None:
        self._prototypes[name] = shape

    def get(self, name: str) -> Shape:
        try:
            prototype = self._prototypes[name]
        except KeyError as exc:
            raise KeyError(f"unknown prototype: {name}") from exc
        return prototype.clone()

    @property
    def names(self) -> list[str]:
        return sorted(self._prototypes)


if __name__ == "__main__":
    cache = ShapeCache()
    cache.load()
    print("available:", cache.names)

    first = cache.get("circle")
    second = cache.get("circle")
    first.style["fill"] = "gold"
    first.size = 99
    print("first: ", first.describe())
    print("second:", second.describe())
    print("independent:", first.style is not second.style)
