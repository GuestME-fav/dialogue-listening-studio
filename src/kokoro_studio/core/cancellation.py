"""Coordinate a generation stop with publication of the finished project."""

from threading import Event, Lock


class GenerationCancelled(Exception):
    """Generation stopped at a safe checkpoint."""


class GenerationControl:
    def __init__(self) -> None:
        self._stopped = Event()
        self._lock = Lock()
        self._saving = False

    @property
    def stopped(self) -> bool:
        return self._stopped.is_set()

    def stop(self) -> bool:
        with self._lock:
            if self._saving:
                return False
            self._stopped.set()
            return True

    def check(self) -> None:
        if self.stopped:
            raise GenerationCancelled

    def begin_save(self) -> None:
        with self._lock:
            self.check()
            self._saving = True
