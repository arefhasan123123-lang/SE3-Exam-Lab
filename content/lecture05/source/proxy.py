"""Session 05 — Proxy: lazy loading, caching, and access control."""

from __future__ import annotations

from typing import Protocol


class Image(Protocol):
    def display(self) -> str: ...


class RealImage:
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self.load_count = 0
        self._load()

    def _load(self) -> None:
        self.load_count += 1
        # Simulate an expensive disk/network operation.
        print(f"[disk] loading {self.filename}")

    def display(self) -> str:
        return f"displaying {self.filename}"


class ImageProxy:
    """Virtual proxy: load on first use, then reuse the real object."""

    def __init__(self, filename: str) -> None:
        self.filename = filename
        self._real: RealImage | None = None

    def display(self) -> str:
        if self._real is None:
            self._real = RealImage(self.filename)
        return self._real.display()


class ProtectedImageProxy:
    """Protection proxy: check permissions before delegating."""

    def __init__(self, image: Image, allowed_roles: set[str]) -> None:
        self._image = image
        self._allowed_roles = allowed_roles

    def display(self, role: str = "guest") -> str:
        if role not in self._allowed_roles:
            return f"access denied for role={role}"
        return self._image.display()


class Internet(Protocol):
    def connect(self, host: str) -> str: ...


class RealInternet:
    def connect(self, host: str) -> str:
        return f"connected to {host}"


class ProxyInternet:
    """Protection proxy from the PDF: block a list of restricted sites."""

    def __init__(self, blocked: set[str] | None = None) -> None:
        self._blocked = blocked or {"ads.example.com", "malware.test"}
        self._real = RealInternet()

    def connect(self, host: str) -> str:
        if host in self._blocked:
            return f"access denied: {host}"
        return self._real.connect(host)


if __name__ == "__main__":
    image = ImageProxy("cover.png")
    print("created (not loaded yet)")
    print(image.display())
    print(image.display())
    print("real loads:", image._real.load_count if image._real else 0)

    protected = ProtectedImageProxy(image, {"admin", "editor"})
    print(protected.display("guest"))
    print(protected.display("admin"))

    internet = ProxyInternet()
    print(internet.connect("university.edu"))
    print(internet.connect("ads.example.com"))
