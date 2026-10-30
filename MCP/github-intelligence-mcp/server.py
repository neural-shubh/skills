
from typing import Any
from collections import Counter

from fastmcp import FastMCP

from database import recent_findings, replace_findings
from github_client import get, get_repo
from repo_scan import scan_markers, search_local_code

mcp = FastMCP("github-intelligence-mcp")


@mcp.tool()
def list_repositories(limit: int = 30) -> dict[str, Any]:
    """List repositories accessible to your GitHub token."""
    repos = get(
        "/user/repos",
        {"per_page": limit, "sort": "updated"}
    )

    return {
        "repositories": [
            {
                "name": r["full_name"],
                "description": r.get("description"),
                "language": r.get("language"),
                "url": r.get("html_url"),
            }
            for r in repos
        ]
    }


@mcp.tool()
def get_repository_overview(repo: str) -> dict:
    """Get basic repository information."""
    info = get_repo(repo)

    return {
        "name": info["full_name"],
        "description": info.get("description"),
        "language": info.get("language"),
        "stars": info.get("stargazers_count"),
        "url": info.get("html_url"),
    }


@mcp.tool()
def search_commits(repo: str, limit: int = 10) -> list[dict]:
    """Get recent commits from a repository."""
    from github_client import client

    settings = client()
    from github_api import split_repo

    owner, name = split_repo(repo, settings["username"])
    commits = get(f"/repos/{owner}/{name}/commits",
                  {"per_page": limit})

    return [
        {
            "sha": c["sha"][:7],
            "message": c["commit"]["message"].splitlines()[0],
            "date": c["commit"]["author"]["date"],
            "url": c["html_url"],
        }
        for c in commits
    ]


@mcp.tool()
def get_commit_details(repo: str, sha: str) -> dict:
    """Get details of a commit."""
    from github_client import client
    from github_api import split_repo

    settings = client()
    owner, name = split_repo(repo, settings["username"])
    commit = get(f"/repos/{owner}/{name}/commits/{sha}")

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
        "url": commit["html_url"],
    }


@mcp.tool()
def search_code(repo: str, query: str, limit: int = 50) -> dict:
    """Search code in a local repository."""
    return search_local_code(repo, query, limit)


@mcp.tool()
def scan_todos(repo: str) -> dict:
    """Find TODO, FIXME, HACK and XXX markers."""
    result = scan_markers(repo)
    replace_findings(repo, result["findings"])
    return result


@mcp.tool()
def get_project_health(repo: str) -> dict:
    """Get a basic project health summary."""
    info = get_repo(repo)
    findings = recent_findings(info["full_name"], 100)

    return {
        "repository": info["full_name"],
        "open_issues": info.get("open_issues_count"),
        "last_updated": info.get("updated_at"),
        "todo_count": len(findings),
        "marker_counts": dict(Counter(
            f["marker"] for f in findings
        )),
        "sample_findings": findings[:10],
    }


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
