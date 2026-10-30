from __future__ import annotations
from pathlib import Path
from .config import LOCAL_REPO_ROOT

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache", "dist", "build", "target", ".next"}
SKIP_SUFFIXES = {".lock", ".min.js", ".map", ".pyc", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".sqlite", ".db"}
MARKERS = ("TODO", "FIXME", "HACK", "XXX")
MAX_FILE_BYTES = 1_000_000
MAX_FILES = 15_000


def resolve_checkout(repo: str) -> Path:
    """Resolve only an immediate child of LOCAL_REPO_ROOT; block path traversal."""
    if not repo or repo in {".", ".."} or any(c in repo for c in ("/", "\\", ":")):
        raise ValueError("Pass a local checkout folder name, not a path.")
    root = LOCAL_REPO_ROOT.resolve()
    target = (root / repo).resolve()
    if target.parent != root:
        raise ValueError("Repository must be an immediate child of LOCAL_REPO_ROOT.")
    if not target.is_dir():
        raise FileNotFoundError(f"No checkout folder named '{repo}' under configured LOCAL_REPO_ROOT.")
    return target


def iter_source_files(root: Path):
    count = 0
    for current, dirs, files in __import__("os").walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (Path(current) / d).is_symlink()]
        for name in files:
            path = Path(current) / name
            if path.is_symlink() or any(name.lower().endswith(s) for s in SKIP_SUFFIXES):
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield path
            count += 1
            if count >= MAX_FILES:
                return


def scan_markers(repo: str, max_findings: int = 500) -> dict:
    root = resolve_checkout(repo)
    results = []
    files_scanned = 0
    for path in iter_source_files(root):
        files_scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            upper = line.upper()
            marker = next((m for m in MARKERS if m in upper), None)
            if marker:
                results.append({
                    "file": path.relative_to(root).as_posix(),
                    "line": line_no,
                    "marker": marker,
                    "evidence": line.strip()[:500],
                })
                if len(results) >= max_findings:
                    break
        if len(results) >= max_findings:
            break
    return {"repository": repo, "checkout": str(root), "files_scanned": files_scanned, "findings": results,
            "truncated": len(results) >= max_findings,
            "note": "Markers are investigation leads, not proof of bugs or incomplete features."}


def search_local_code(repo: str, query: str, limit: int = 50) -> dict:
    if not query.strip() or len(query) > 200:
        raise ValueError("Query must contain 1–200 characters.")
    root = resolve_checkout(repo)
    needle = query.casefold()
    hits = []
    scanned = 0
    for path in iter_source_files(root):
        scanned += 1
        try:
            with path.open("r", encoding="utf-8") as stream:
                for line_no, line in enumerate(stream, 1):
                    if needle in line.casefold():
                        hits.append({"file": path.relative_to(root).as_posix(), "line": line_no, "text": line.strip()[:500]})
                        if len(hits) >= limit:
                            return {"repository": repo, "query": query, "files_scanned": scanned, "hits": hits, "truncated": True}
        except (UnicodeDecodeError, OSError):
            continue
    return {"repository": repo, "query": query, "files_scanned": scanned, "hits": hits, "truncated": False}
