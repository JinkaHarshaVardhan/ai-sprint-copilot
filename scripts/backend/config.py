"""Backward-compatible config facade — values come from .env via project loader."""

from scripts.backend.project_config.env_parser import load_env_settings
from scripts.backend.project_config.project_context import get_project_context
from scripts.backend.project_config.project_loader import (
    build_project_context,
    reload_project,
)

_settings = load_env_settings()

GITHUB_TOKEN = _settings.github_token

GITHUB_REPO = (
    _settings.github_repos[0]
    if _settings.github_repos
    else ""
)

GITHUB_REPOS = _settings.github_repos

GITHUB_BRANCH = _settings.github_branch

SYNC_GITHUB = _settings.sync_github

PLANE_API_KEY = _settings.plane_api_key

PLANE_WORKSPACE_SLUG = _settings.plane_workspace_id

PLANE_WORKSPACE_ID = _settings.plane_workspace_id

PLANE_PROJECT_ID = _settings.plane_project_uuid

PLANE_PROJECT_UUID = _settings.plane_project_uuid

SYNC_PLANE = _settings.sync_plane

PROJECT_NAME = _settings.project_name

PROJECT_DOMAIN = _settings.project_domain

AUTO_DISCOVERY = _settings.auto_discovery

REFRESH_INTERVAL_MIN = _settings.refresh_interval_min

LLM_PROVIDER = _settings.llm_provider

OLLAMA_MODEL = _settings.ollama_model

OLLAMA_HOST = _settings.ollama_host


def refresh_config_exports():

    global _settings, GITHUB_TOKEN, GITHUB_REPO, GITHUB_REPOS
    global GITHUB_BRANCH, SYNC_GITHUB, PLANE_API_KEY
    global PLANE_WORKSPACE_SLUG, PLANE_WORKSPACE_ID
    global PLANE_PROJECT_ID, PLANE_PROJECT_UUID, SYNC_PLANE
    global PROJECT_NAME, PROJECT_DOMAIN, AUTO_DISCOVERY
    global REFRESH_INTERVAL_MIN, LLM_PROVIDER, OLLAMA_MODEL
    global OLLAMA_HOST

    _settings = load_env_settings()

    GITHUB_TOKEN = _settings.github_token

    GITHUB_REPO = (
        _settings.github_repos[0]
        if _settings.github_repos
        else ""
    )

    GITHUB_REPOS = _settings.github_repos

    GITHUB_BRANCH = _settings.github_branch

    SYNC_GITHUB = _settings.sync_github

    PLANE_API_KEY = _settings.plane_api_key

    PLANE_WORKSPACE_SLUG = _settings.plane_workspace_id

    PLANE_WORKSPACE_ID = _settings.plane_workspace_id

    PLANE_PROJECT_ID = _settings.plane_project_uuid

    PLANE_PROJECT_UUID = _settings.plane_project_uuid

    SYNC_PLANE = _settings.sync_plane

    PROJECT_NAME = _settings.project_name

    PROJECT_DOMAIN = _settings.project_domain

    AUTO_DISCOVERY = _settings.auto_discovery

    REFRESH_INTERVAL_MIN = _settings.refresh_interval_min

    LLM_PROVIDER = _settings.llm_provider

    OLLAMA_MODEL = _settings.ollama_model

    OLLAMA_HOST = _settings.ollama_host
