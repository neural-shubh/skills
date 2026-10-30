from typing import Any
from collections import Counter
from fastmcp import FastMCP
from .config import GITHUB_USERNAME
from .database import recent_findings, replace_findings
from .github_client import GitHubClient, mcp
from .repo_scan import scan_markers, search_local_code

def client():
    return GitHubClient()

@mcp.tool()
def list_repositories(limit: int = 30) -> dict[str, Any]:
    """List repositories accessible to your GitHub token."""
    repos = client().get(
        "/user/repos",
        {'per_page': limit, 'sort': 'updated'}
    )
    return {
        "repositories": [
            {
                "name": r["full_name"],
                "descriptoin": r.get("description"),
                "language": r.get("language"),
                "url": r.get("html_url"),
            }
            for r in repos
        ]
    }

@mcp.tool
def search_commits(repo: str, limit: int = 10) -> list[dict]:
    """Get recent commits from a repository."""
    owner, name = client().split_repo(repo, GITHUB_USERNAME)
    commits = client.get(
        f"/repos/{owner}/{name}/commits",
        {"per_page": limit}
    )

    return [
        {
            "sha": c["sha"][:7],
            "message": c["commit"]["message"].splitlines()[0],
            "date": c["commit"]["author"]["date"],
            "url": c["html_url"]
        }
        for c in commits
    ]

@mcp.tool
def get_commits_details(repo: str, sha: str) -> dict:
    """Get details of a commit."""
    owner, name = client().split_repo(repo, GITHUB_USERNAME)
    commit = client().get(f"/repos/{owner}/{name}/commits/{sha}")

    return {
        "message": commit["commit"]["message"],
        "stats": commit.get("stats"),
        "files": [
            {
                "file": f["filename"],
                "status": f["status"],
                "changes": f["changes"],
            }
            for f in commit.get("files", [])
        ],
        "url": commit["html_url"]
    }

@mcp.tool()
def search_code()