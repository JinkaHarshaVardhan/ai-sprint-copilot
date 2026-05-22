from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from scripts.backend.project_config.project_context import ProjectContext


class SourceRegistry:

    def __init__(self, context: ProjectContext):

        self._context = context

    def bootstrap_cache(self) -> Dict[str, Any]:

        return {
            "github": {
                "repos": list(self._context.repos),
                "branch": self._context.github_branch,
                "last_sync": None,
            },
            "plane": {
                "workspace": self._context.workspace,
                "project_uuid": self._context.plane_uuid,
                "last_sync": None,
            },
            "loaded_at": datetime.now(timezone.utc).isoformat(),
        }

    def active_repos(self) -> List[str]:

        if not self._context.sync_github:

            return []

        return list(self._context.repos)

    def plane_binding(self) -> Dict[str, str]:

        if not self._context.sync_plane:

            return {
                "workspace": "",
                "project_uuid": "",
            }

        return {
            "workspace": self._context.workspace,
            "project_uuid": self._context.plane_uuid,
        }

    def touch_github_sync(self):

        self._context.cache.setdefault("github", {})[
            "last_sync"
        ] = datetime.now(timezone.utc).isoformat()

    def touch_plane_sync(self):

        self._context.cache.setdefault("plane", {})[
            "last_sync"
        ] = datetime.now(timezone.utc).isoformat()

    def update_repos(self, repos: List[str]):

        self._context.repos = list(repos)

        self._context.cache.setdefault("github", {})[
            "repos"
        ] = list(repos)

    def update_plane(
        self,
        workspace: str,
        project_uuid: str,
    ):

        self._context.workspace = workspace

        self._context.plane_uuid = project_uuid

        plane_cache = self._context.cache.setdefault("plane", {})

        plane_cache["workspace"] = workspace

        plane_cache["project_uuid"] = project_uuid


_registry: Optional[SourceRegistry] = None


def get_source_registry() -> SourceRegistry:

    global _registry

    from scripts.backend.project_config.project_context import (
        get_project_context,
    )

    if _registry is None:

        _registry = SourceRegistry(get_project_context())

    return _registry


def reset_source_registry():

    global _registry

    _registry = None
