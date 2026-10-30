
from github_api import gh, load_settings, split_repo
from fastmcp import FastMCP

mcp = FastMCP("github-intelligence-mcp")


@mcp.tool()
def get_repository_overview(repo: str) -> dict:
    """Get basic repository information."""

    settings = load_settings()
    owner, name = split_repo(repo, settings["username"])

    info = gh(
        "GET",
        f"/repos/{owner}/{name}",
        settings["token"]
    )

    return {
        "name": info["full_name"],
        "description": info.get("description"),
        "language": info.get("language"),
        "stars": info.get("stargazers_count"),
        "url": info.get("html_url"),
    }
