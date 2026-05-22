from typing import Any, Dict, List


class ProjectMemory:

    def __init__(self, project_name: str):

        self._project_name = project_name

        self._entries: List[Dict[str, Any]] = []

        self._version = 0

    def rebuild(self, project_name=None):

        if project_name:

            self._project_name = project_name

        self._entries = []

        self._version += 1

    def add(self, key: str, value: Any):

        self._entries.append(
            {
                "key": key,
                "value": value,
            }
        )

        if len(self._entries) > 50:

            self._entries = self._entries[-50:]

    def snapshot(self) -> Dict[str, Any]:

        return {
            "project": self._project_name,
            "version": self._version,
            "entries": list(self._entries),
        }


_memory = None


def get_project_memory() -> ProjectMemory:

    global _memory

    if _memory is None:

        from scripts.backend.project_config.project_context import (
            get_project_context,
        )

        _memory = ProjectMemory(
            get_project_context().name
        )

    return _memory


def reset_project_memory():

    global _memory

    _memory = None
