from __future__ import annotations
from pathlib import Path
from .config import DB_PATH
from datetime import datetime, timezone
import json
import sqlite3

def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS findings (
        id INTEGER PRIMARY KEY,
        repository TEXT NOT NULL,
        finding_type TEXT NOT NULL,
        file_path TEXT NOT NULL,
        line_number INTEGER NOT NULL,
        marker TEXT NOT NULL,
        evidence TEXT NOT NULL,
        scanned_at TEXT NOT NULL,
        UNIQUE(repository, file_path, line_number, marker)
    )""")
    db.commit()
    return db

def replace_findings(repository: str, findings: list[dict]) -> int:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as db:
        db.execute("DELETE FROM findings WHERE repository = ?", (repository,))
        db.executemany(
            "INSERT OR REPLACE INTO findings(repository,finding_type,file_path,line_number,marker,evidence,scanned_at) VALUES(?,?,?,?,?,?,?)",
            [(repository, "unfinished_work", f["file"], f["line"], f["marker"], f["evidence"], stamp) for f in findings],
        )
        return len(findings)

def recent_findings(repository: str, limit: int = 100) -> list[dict]:
    with connect() as db:
        rows = db.execute("SELECT finding_type,file_path,line_number,marker,evidence,scanned_at FROM findings WHERE repository=? ORDER BY file_path,line_number LIMIT ?", (repository, limit)).fetchall()
        return [dict(row) for row in rows]