from fastmcp import FastMCP
from . import tools
from .database import initialize_database

mcp = FastMCP("Reserch Project Copilot")

@mcp.tool
def list_projects() -> list[dict]:
    """List projects registered in the local research database."""
    return tools.list_projects()

def search_exp(projects: str, keyword: str) -> list[dict]:
    """Search experiment records by exact project name and a keyword."""
    return tools.search_exp(projects, keyword)

def compare_exp(experiment_id_a: int, experiment_id_b: int) -> dict:
    """Compare two experiment records. Delta is B minus A; metric direction varies."""
    return tools.compare_exp(experiment_id_a, experiment_id_b)

def main() -> None:
    initialize_database()
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()