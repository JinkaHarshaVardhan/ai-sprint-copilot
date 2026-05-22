from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class ProjectContext:

    name: str

    repos: List[str] = field(default_factory=list)

    plane_uuid: str = ""

    workspace: str = ""

    domain: str = ""

    github_branch: str = "main"

    sync_github: bool = True

    sync_plane: bool = True

    cache: Dict[str, Any] = field(default_factory=dict)

    memory: Dict[str, Any] = field(default_factory=dict)

    sync_state: Dict[str, Any] = field(default_factory=dict)

    github_token: str = ""

    plane_api_key: str = ""

    auto_discovery: bool = True

    refresh_interval_min: int = 15

    loaded_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    def repo_count(self) -> int:

        return len(self.repos)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "name": self.name,
            "repos": list(self.repos),
            "repo_count": self.repo_count(),
            "plane_uuid": self.plane_uuid,
            "workspace": self.workspace,
            "domain": self.domain,
            "github_branch": self.github_branch,
            "sync_github": self.sync_github,
            "sync_plane": self.sync_plane,
            "cache": dict(self.cache),
            "memory": dict(self.memory),
            "sync_state": dict(self.sync_state),
            "auto_discovery": self.auto_discovery,
            "refresh_interval_min": self.refresh_interval_min,
            "loaded_at": self.loaded_at,
        }


_context: Optional[ProjectContext] = None


def get_project_context() -> ProjectContext:

    global _context

    if _context is None:

        from scripts.backend.project_config.project_loader import (
            build_project_context,
        )

        _context = build_project_context()

    return _context


def set_project_context(context: ProjectContext) -> ProjectContext:

    global _context

    _context = context

    return _context


def reset_project_context():

    global _context

    _context = None
