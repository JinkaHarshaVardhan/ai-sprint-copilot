from scripts.integrations.github.github_client import (
    get_repo
)

from scripts.backend.config import (
    GITHUB_REPO
)


def get_commits():

    repo = get_repo(
        GITHUB_REPO
    )

    commits = repo.get_commits()

    result = []

    for commit in commits[:10]:

        result.append(
            {
                "message":
                commit.commit.message,

                "author":
                str(
                    commit.author
                )
            }
        )

    return result


def get_pull_requests():

    repo = get_repo(
        GITHUB_REPO
    )

    pulls = repo.get_pulls()

    result = []

    for pr in pulls:

        result.append(
            {
                "title":
                pr.title,

                "state":
                pr.state
            }
        )

    return result


def get_contributors():

    repo = get_repo(
        GITHUB_REPO
    )

    contributors = repo.get_contributors()

    result = []

    for user in contributors:

        result.append(
            {
                "name":
                user.login
            }
        )

    return result