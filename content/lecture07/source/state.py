"""Session 07 — State: an object changes behavior when its internal state changes."""

from __future__ import annotations

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Example 1: document lifecycle (Draft -> Moderation -> Published)
# ---------------------------------------------------------------------------
class DocumentState(ABC):
    name = "?"

    def __init__(self, document: "Document") -> None:
        self.document = document

    @abstractmethod
    def publish(self, role: str) -> None: ...

    @abstractmethod
    def edit(self, content: str) -> None: ...


class Draft(DocumentState):
    name = "draft"

    def publish(self, role: str) -> None:
        print("draft -> moderation")
        self.document.change_state(Moderation(self.document))

    def edit(self, content: str) -> None:
        self.document.content = content


class Moderation(DocumentState):
    name = "moderation"

    def publish(self, role: str) -> None:
        if role != "admin":
            raise PermissionError("only an admin can publish a document in moderation")
        print("moderation -> published")
        self.document.change_state(Published(self.document))

    def edit(self, content: str) -> None:
        print("editing in moderation sends the document back to draft")
        self.document.content = content
        self.document.change_state(Draft(self.document))


class Published(DocumentState):
    name = "published"

    def publish(self, role: str) -> None:
        print("already published: nothing to do")

    def edit(self, content: str) -> None:
        raise PermissionError("published documents cannot be edited directly")


class Document:
    def __init__(self, content: str) -> None:
        self.content = content
        self._state: DocumentState = Draft(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state: DocumentState) -> None:
        self._state = state

    def publish(self, role: str = "author") -> None:
        self._state.publish(role)

    def edit(self, content: str) -> None:
        self._state.edit(content)


# ---------------------------------------------------------------------------
# Example 2: media player (Ready / Locked / Playing), mirroring the PDF
# ---------------------------------------------------------------------------
class PlayerState(ABC):
    name = "?"

    def __init__(self, player: "AudioPlayer") -> None:
        self.player = player

    def click_lock(self) -> None: ...
    def click_play(self) -> None: ...
    def click_next(self) -> None: ...
    def click_previous(self) -> None: ...


class LockedState(PlayerState):
    name = "locked"

    def click_lock(self) -> None:
        self.player.change_state(
            PlayingState(self.player) if self.player.playing else ReadyState(self.player)
        )


class ReadyState(PlayerState):
    name = "ready"

    def click_lock(self) -> None:
        self.player.change_state(LockedState(self.player))

    def click_play(self) -> None:
        self.player.start_playback()
        self.player.change_state(PlayingState(self.player))

    def click_next(self) -> None:
        self.player.next_song()

    def click_previous(self) -> None:
        self.player.previous_song()


class PlayingState(PlayerState):
    name = "playing"

    def click_lock(self) -> None:
        self.player.change_state(LockedState(self.player))

    def click_play(self) -> None:
        self.player.stop_playback()
        self.player.change_state(ReadyState(self.player))

    def click_next(self) -> None:
        self.player.next_song()

    def click_previous(self) -> None:
        self.player.previous_song()


class AudioPlayer:
    def __init__(self, playlist: list[str]) -> None:
        if not playlist:
            raise ValueError("playlist cannot be empty")
        self.playlist = list(playlist)
        self.index = 0
        self.playing = False
        self._state: PlayerState = ReadyState(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state: PlayerState) -> None:
        self._state = state

    def start_playback(self) -> None:
        self.playing = True

    def stop_playback(self) -> None:
        self.playing = False

    def next_song(self) -> None:
        self.index = (self.index + 1) % len(self.playlist)

    def previous_song(self) -> None:
        self.index = (self.index - 1) % len(self.playlist)

    def click_lock(self) -> None:
        self._state.click_lock()

    def click_play(self) -> None:
        self._state.click_play()

    def click_next(self) -> None:
        self._state.click_next()

    def click_previous(self) -> None:
        self._state.click_previous()


if __name__ == "__main__":
    doc = Document("Draft text")
    print("state:", doc.state)
    doc.edit("Better draft text")
    doc.publish()
    print("state:", doc.state)
    try:
        doc.publish(role="author")
    except PermissionError as exc:
        print("blocked:", exc)
    doc.publish(role="admin")
    print("state:", doc.state)

    print("--- audio player ---")
    player = AudioPlayer(["Song A", "Song B", "Song C"])
    print("state:", player.state)
    player.click_play()
    print("state:", player.state, "playing:", player.playing)
    player.click_next()
    print("song:", player.playlist[player.index])
    player.click_play()
    print("state:", player.state, "playing:", player.playing)
    player.click_lock()
    print("state:", player.state)
    player.click_lock()
    print("state:", player.state)
