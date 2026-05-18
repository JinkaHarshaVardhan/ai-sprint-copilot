from github import Github

from backend.config import (
    GITHUB_TOKEN
)

client = Github(
    GITHUB_TOKEN
)

def get_repo(repo_name):

    return client.get_repo(
        repo_name
    )