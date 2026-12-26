"""Session 05 — Composite: treat leaves and containers uniformly."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Node(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def size(self) -> int:
        """Size in bytes."""

    @abstractmethod
    def render(self, depth: int = 0) -> str: ...


class File(Node):
    def __init__(self, name: str, size_bytes: int) -> None:
        super().__init__(name)
        if size_bytes < 0:
            raise ValueError("size cannot be negative")
        self._size = size_bytes

    def size(self) -> int:
        return self._size

    def render(self, depth: int = 0) -> str:
        return "  " * depth + f"- {self.name} ({self._size} B)"


class Folder(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: list[Node] = []

    def add(self, node: Node) -> None:
        if node is self:
            raise ValueError("a folder cannot contain itself")
        self._children.append(node)

    def remove(self, node: Node) -> None:
        self._children.remove(node)

    @property
    def children(self) -> tuple[Node, ...]:
        return tuple(self._children)

    def size(self) -> int:
        return sum(child.size() for child in self._children)

    def render(self, depth: int = 0) -> str:
        lines = ["  " * depth + f"+ {self.name}/"]
        lines.extend(child.render(depth + 1) for child in self._children)
        return "\n".join(lines)


if __name__ == "__main__":
    root = Folder("project")
    src = Folder("src")
    src.add(File("app.py", 1200))
    src.add(File("models.py", 800))
    root.add(src)
    root.add(File("README.md", 400))
    print(root.render())
    print("total bytes:", root.size())
