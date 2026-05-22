import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv


def _repo_root() -> Path:

    return Path(__file__).resolve().parents[3]


def resolve_env_path() -> Path:

    return _repo_root() / ".env"


def _parse_bool(value: Optional[str], default: bool = False) -> bool:

    if value is None:

        return default

    return value.strip().lower() in ("1", "true", "yes", "on")


def _parse_repos(raw: Optional[str], legacy_single: Optional[str]) -> List[str]:

    if raw:

        return [
            item.strip()
            for item in raw.split(",")
            if item.strip()
        ]

    if legacy_single and legacy_single.strip():

        return [legacy_single.strip()]

    return []


@dataclass
class EnvSettings:

    github_token: str = ""

    github_repos: List[str] = field(default_factory=list)

    github_branch: str = "main"

    sync_github: bool = True

    plane_api_key: str = ""

    plane_workspace_id: str = ""

    plane_project_uuid: str = ""

    sync_plane: bool = True

    project_name: str = "default"

    project_domain: str = ""

    auto_discovery: bool = True

    refresh_interval_min: int = 15

    ollama_model: str = "qwen3"

    llm_provider: str = "ollama"

    ollama_host: str = "http://localhost:11434"

    env_path: str = ""

    def fingerprint(self) -> str:

        return "|".join(
            [
                self.project_name,
                ",".join(self.github_repos),
                self.plane_project_uuid,
                self.plane_workspace_id,
                str(self.sync_github),
                str(self.sync_plane),
            ]
        )


def load_env_settings(
    env_path: Optional[Path] = None,
    use_dotenv: bool = True,
) -> EnvSettings:

    path = env_path or resolve_env_path()

    if use_dotenv and path.exists():

        load_dotenv(path, override=True)

    legacy_repo = os.getenv("GITHUB_REPO")

    legacy_workspace = os.getenv("PLANE_WORKSPACE_SLUG")

    legacy_project = os.getenv("PLANE_PROJECT_ID")

    repos = _parse_repos(
        os.getenv("GITHUB_REPOS"),
        legacy_repo,
    )

    workspace = (
        os.getenv("PLANE_WORKSPACE_ID")
        or legacy_workspace
        or ""
    )

    plane_uuid = (
        os.getenv("PLANE_PROJECT_UUID")
        or legacy_project
        or ""
    )

    return EnvSettings(
        github_token=os.getenv("GITHUB_TOKEN", ""),
        github_repos=repos,
        github_branch=os.getenv("GITHUB_BRANCH", "main"),
        sync_github=_parse_bool(
            os.getenv("SYNC_GITHUB"),
            True,
        ),
        plane_api_key=os.getenv("PLANE_API_KEY", ""),
        plane_workspace_id=workspace,
        plane_project_uuid=plane_uuid,
        sync_plane=_parse_bool(
            os.getenv("SYNC_PLANE"),
            True,
        ),
        project_name=os.getenv(
            "PROJECT_NAME",
            "default",
        ),
        project_domain=os.getenv("PROJECT_DOMAIN", ""),
        auto_discovery=_parse_bool(
            os.getenv("AUTO_DISCOVERY"),
            True,
        ),
        refresh_interval_min=int(
            os.getenv("REFRESH_INTERVAL_MIN", "15") or "15"
        ),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen3"),
        llm_provider=os.getenv("LLM_PROVIDER", "ollama"),
        ollama_host=os.getenv(
            "OLLAMA_HOST",
            "http://localhost:11434",
        ),
        env_path=str(path),
    )
