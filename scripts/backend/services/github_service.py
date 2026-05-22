from typing import Any, Dict, List

from scripts.integrations.github.github_client import get_repo
from scripts.backend.project_config.project_context import get_project_context
from scripts.backend.project_config.source_registry import get_source_registry


def _active_repos() -> List[str]:

    return get_source_registry().active_repos()


def _aggregate_by_repo(
    fetch_fn,
    limit_per_repo: int = 10,
) -> List[Dict[str, Any]]:

    results = []

    for repo_name in _active_repos():

        try:

            repo = get_repo(repo_name)

            items = fetch_fn(repo, limit_per_repo)

            for item in items:

                item["repo"] = repo_name

                results.append(item)

        except Exception:

            continue

    registry = get_source_registry()

    registry.touch_github_sync()

    return results


def _fetch_commits(repo, limit: int):

    commits = repo.get_commits()

    result = []

    for commit in commits[:limit]:

        result.append(
            {
                "message": commit.commit.message,
                "author": str(commit.author),
            }
        )

    return result


def _fetch_pulls(repo, limit: int):

    pulls = repo.get_pulls()

    result = []

    for pr in pulls:

        if len(result) >= limit:

            break

        result.append(
            {
                "title": pr.title,
                "state": pr.state,
            }
        )

    return result


def _fetch_contributors(repo, limit: int):

    contributors = repo.get_contributors()

    result = []

    for user in contributors:

        if len(result) >= limit:

            break

        result.append({"name": user.login})

    return result


def get_commits():

    return _aggregate_by_repo(_fetch_commits)


def get_pull_requests():

    return _aggregate_by_repo(_fetch_pulls)


def get_contributors():

    return _aggregate_by_repo(_fetch_contributors, limit_per_repo=50)


def get_open_pull_requests():

    results = []

    for repo_name in _active_repos():

        try:

            repo = get_repo(repo_name)

            pulls = repo.get_pulls(state="open")

            for pr in pulls:

                results.append(
                    {
                        "title": pr.title,
                        "state": pr.state,
                        "created_at": pr.created_at,
                        "repo": repo_name,
                    }
                )

        except Exception:

            continue

    return results


def get_today_commits() -> List[Dict[str, Any]]:

    from datetime import date

    today = date.today()

    all_commits = get_commits()

    return [
        commit
        for commit in all_commits
        if today.isoformat() in str(commit.get("message", ""))
        or "today" in str(commit.get("message", "")).lower()
    ]


def get_project_github_summary() -> Dict[str, Any]:

    ctx = get_project_context()

    return {
        "project": ctx.name,
        "repos": list(ctx.repos),
        "branch": ctx.github_branch,
        "sync_github": ctx.sync_github,
    }
