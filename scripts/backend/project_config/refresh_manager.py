from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from scripts.backend.project_config.env_parser import (
    EnvSettings,
    load_env_settings,
)
from scripts.backend.project_config.project_loader import reload_project
from scripts.backend.project_config.project_memory import (
    get_project_memory,
    reset_project_memory,
)
from scripts.backend.project_config.source_registry import reset_source_registry


class ProjectEventType:

    PROJECT_CHANGED = "PROJECT_CHANGED"

    REPO_UPDATED = "REPO_UPDATED"

    PLANE_UPDATED = "PLANE_UPDATED"

    MEMORY_REBUILT = "MEMORY_REBUILT"

    GRAPH_REFRESHED = "GRAPH_REFRESHED"


class RefreshManager:

    def __init__(self):

        self._events: List[Dict[str, Any]] = []

        self._last_fingerprint: Optional[str] = None

        self._last_refresh: Optional[str] = None

    def emit(self, event_type: str, detail: str = ""):

        self._events.append(
            {
                "type": event_type,
                "detail": detail,
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
            }
        )

        if len(self._events) > 100:

            self._events = self._events[-100:]

    def get_events(self) -> List[Dict[str, Any]]:

        return list(self._events)

    def clear_events(self):

        self._events = []

    def reload(
        self,
        settings: Optional[EnvSettings] = None,
    ) -> Dict[str, Any]:

        env = settings or load_env_settings()

        fingerprint = env.fingerprint()

        changed_project = (
            self._last_fingerprint is not None
            and fingerprint != self._last_fingerprint
        )

        old_env = (
            load_env_settings()
            if self._last_fingerprint
            else env
        )

        from scripts.backend import config as legacy_config

        legacy_config.refresh_config_exports()

        context = reload_project(env)

        reset_source_registry()

        reset_project_memory()

        memory = get_project_memory()

        memory.rebuild(context.name)

        context.memory = memory.snapshot()

        repo_changed = (
            old_env.github_repos != env.github_repos
        )

        plane_changed = (
            old_env.plane_project_uuid != env.plane_project_uuid
            or old_env.plane_workspace_id != env.plane_workspace_id
        )

        if changed_project:

            self.emit(
                ProjectEventType.PROJECT_CHANGED,
                context.name,
            )

        if repo_changed:

            self.emit(
                ProjectEventType.REPO_UPDATED,
                ",".join(env.github_repos),
            )

        if plane_changed:

            self.emit(
                ProjectEventType.PLANE_UPDATED,
                env.plane_project_uuid,
            )

        self.emit(
            ProjectEventType.MEMORY_REBUILT,
            context.name,
        )

        self._refresh_runtime(context)

        self.emit(
            ProjectEventType.GRAPH_REFRESHED,
            "langgraph",
        )

        self._last_fingerprint = fingerprint

        self._last_refresh = datetime.now(
            timezone.utc
        ).isoformat()

        context.sync_state["last_refresh"] = self._last_refresh

        context.sync_state["events"] = self.get_events()[-10:]

        return context.to_dict()

    def _refresh_runtime(self, context):

        from a2a.core.agent_registry import reset_agent_registry

        from workflow.langgraph.graph_builder import reset_graph

        from scripts.memory.memory_manager import (
            reset_memory_manager,
        )

        reset_agent_registry()

        reset_graph()

        reset_memory_manager(max_items=10)

        context.cache["agent_cards_refreshed"] = True

    def bootstrap(self) -> Dict[str, Any]:

        env = load_env_settings()

        from scripts.backend import config as legacy_config

        legacy_config.refresh_config_exports()

        self._last_fingerprint = env.fingerprint()

        context = reload_project(env)

        self._last_refresh = datetime.now(
            timezone.utc
        ).isoformat()

        context.sync_state["last_refresh"] = self._last_refresh

        return context.to_dict()

    def status(self) -> Dict[str, Any]:

        from scripts.backend.project_config.project_context import (
            get_project_context,
        )

        context = get_project_context()

        return {
            "project": context.to_dict(),
            "last_refresh": self._last_refresh,
            "events": self.get_events(),
        }


_manager: Optional[RefreshManager] = None


def get_refresh_manager() -> RefreshManager:

    global _manager

    if _manager is None:

        _manager = RefreshManager()

    return _manager
