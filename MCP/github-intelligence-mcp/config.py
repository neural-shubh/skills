from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "").strip()
LOCAL_REPO_ROOT = Path(os.getenv("LOCAL_REPO_ROOT", str(BASE_DIR / "repos"))).expanduser().resolve()
DB_PATH = Path(os.getenv("INTEL_DB_PATH", str(BASE_DIR / "data" / "intelligence.sqlite3"))).expanduser().resolve()


def require_token() -> str:
    if not GITHUB_TOKEN:
        raise RuntimeError("GITHUB_TOKEN is missing. Configure it in the MCP server's .env or environment.")
    return GITHUB_TOKEN
