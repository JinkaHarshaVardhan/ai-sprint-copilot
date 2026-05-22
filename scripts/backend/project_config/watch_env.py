import threading
from pathlib import Path
from typing import Optional

from scripts.backend.project_config.env_parser import resolve_env_path
from scripts.backend.project_config.refresh_manager import get_refresh_manager


class EnvWatcher:

    def __init__(
        self,
        env_path: Optional[Path] = None,
        poll_seconds: float = 2.0,
    ):

        self._env_path = env_path or resolve_env_path()

        self._poll_seconds = poll_seconds

        self._last_mtime: float = 0.0

        self._thread = None

        self._stop = threading.Event()

    def _read_mtime(self) -> float:

        if not self._env_path.exists():

            return 0.0

        return self._env_path.stat().st_mtime

    def poll_once(self) -> bool:

        current = self._read_mtime()

        if self._last_mtime == 0.0:

            self._last_mtime = current

            return False

        if current != self._last_mtime:

            self._last_mtime = current

            get_refresh_manager().reload()

            return True

        return False

    def _loop(self):

        while not self._stop.is_set():

            try:

                self.poll_once()

            except Exception:

                pass

            self._stop.wait(self._poll_seconds)

    def start(self):

        if self._thread and self._thread.is_alive():

            return

        self._stop.clear()

        self._thread = threading.Thread(
            target=self._loop,
            name="env-watcher",
            daemon=True,
        )

        self._thread.start()

    def stop(self):

        self._stop.set()

        if self._thread:

            self._thread.join(timeout=1.0)


_watcher: Optional[EnvWatcher] = None


def start_env_watcher(poll_seconds: float = 2.0) -> EnvWatcher:

    global _watcher

    if _watcher is None:

        _watcher = EnvWatcher(poll_seconds=poll_seconds)

        _watcher.start()

    return _watcher
