from typing import Optional

from scripts.backend.project_config.env_parser import (
    EnvSettings,
    load_env_settings,
)
from scripts.backend.project_config.project_context import (
    ProjectContext,
    set_project_context,
)
from scripts.backend.project_config.project_memory import ProjectMemory
from scripts.backend.project_config.source_registry import SourceRegistry


def build_project_context(
    settings: Optional[EnvSettings] = None,
) -> ProjectContext:

    env = settings or load_env_settings()

    memory_store = ProjectMemory(env.project_name)

    context = ProjectContext(
        name=env.project_name,
        repos=list(env.github_repos),
        plane_uuid=env.plane_project_uuid,
        workspace=env.plane_workspace_id,
        domain=env.project_domain,
        github_branch=env.github_branch,
        sync_github=env.sync_github,
        sync_plane=env.sync_plane,
        github_token=env.github_token,
        plane_api_key=env.plane_api_key,
        auto_discovery=env.auto_discovery,
        refresh_interval_min=env.refresh_interval_min,
        memory=memory_store.snapshot(),
        sync_state={
            "github": "enabled" if env.sync_github else "disabled",
            "plane": "enabled" if env.sync_plane else "disabled",
            "github_configured": bool(
                env.github_token and env.github_repos
            ),
            "plane_configured": bool(
                env.plane_api_key
                and env.plane_workspace_id
                and env.plane_project_uuid
            ),
        },
    )

    registry = SourceRegistry(context)

    context.cache = registry.bootstrap_cache()

    set_project_context(context)

    return context


def reload_project(
    settings: Optional[EnvSettings] = None,
) -> ProjectContext:

    from scripts.backend.project_config.project_context import (
        reset_project_context,
    )

    reset_project_context()

    return build_project_context(settings)
