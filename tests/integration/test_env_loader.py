from pathlib import Path

import pytest

from scripts.backend.project_config.env_parser import load_env_settings

MISSING_ENV = Path(__file__).parent / "_no_env_file_.env"


@pytest.fixture
def clean_env(monkeypatch):

    keys = [
        "GITHUB_TOKEN",
        "GITHUB_REPOS",
        "GITHUB_REPO",
        "GITHUB_BRANCH",
        "SYNC_GITHUB",
        "PLANE_API_KEY",
        "PLANE_WORKSPACE_ID",
        "PLANE_WORKSPACE_SLUG",
        "PLANE_PROJECT_UUID",
        "PLANE_PROJECT_ID",
        "SYNC_PLANE",
        "PROJECT_NAME",
        "PROJECT_DOMAIN",
        "AUTO_DISCOVERY",
        "REFRESH_INTERVAL_MIN",
        "OLLAMA_MODEL",
    ]

    for key in keys:

        monkeypatch.delenv(key, raising=False)

    yield


def test_load_multi_repos_from_github_repos(clean_env, monkeypatch):

    monkeypatch.setenv("GITHUB_REPOS", "org/a, org/b")

    monkeypatch.setenv("PROJECT_NAME", "demo")

    settings = load_env_settings(env_path=MISSING_ENV)

    assert settings.github_repos == ["org/a", "org/b"]

    assert settings.project_name == "demo"


def test_legacy_github_repo_fallback(clean_env, monkeypatch):

    monkeypatch.setenv("GITHUB_REPO", "legacy/repo")

    settings = load_env_settings(env_path=MISSING_ENV)

    assert settings.github_repos == ["legacy/repo"]


def test_plane_uuid_and_workspace_aliases(clean_env, monkeypatch):

    monkeypatch.setenv("PLANE_WORKSPACE_SLUG", "ws-slug")

    monkeypatch.setenv("PLANE_PROJECT_ID", "uuid-123")

    settings = load_env_settings(env_path=MISSING_ENV)

    assert settings.plane_workspace_id == "ws-slug"

    assert settings.plane_project_uuid == "uuid-123"


def test_sync_flags_default_true(clean_env, monkeypatch):

    settings = load_env_settings(env_path=MISSING_ENV)

    assert settings.sync_github is True

    assert settings.sync_plane is True


def test_refresh_interval_and_ollama_model(clean_env, monkeypatch):

    monkeypatch.setenv("REFRESH_INTERVAL_MIN", "30")

    monkeypatch.setenv("OLLAMA_MODEL", "qwen3")

    settings = load_env_settings(env_path=MISSING_ENV)

    assert settings.refresh_interval_min == 30

    assert settings.ollama_model == "qwen3"
