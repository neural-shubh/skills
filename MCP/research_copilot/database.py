"""SQLite setup and small synthetic seed dataset."""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parents[2] / "data" / "research_copilot.sqlite3"


def database_path() -> Path:
    return Path(os.environ.get("RESEARCH_COPILOT_DB", str(DEFAULT_DB))).expanduser()


def connect() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database() -> None:
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL DEFAULT '',
            repository_path TEXT
        );

        CREATE TABLE IF NOT EXISTS experiments (
            id INTEGER PRIMARY KEY,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            configuration_json TEXT NOT NULL DEFAULT '{}',
            metrics_json TEXT NOT NULL DEFAULT '{}',
            notes TEXT NOT NULL DEFAULT '',
            is_synthetic INTEGER NOT NULL DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_experiments_project
        ON experiments(project_id);
        """)

        # Seed only when the database has no project rows.
        count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if count == 0:
            reid_id = conn.execute(
                "INSERT INTO projects(name, description) VALUES (?, ?)",
                ("Person Re-ID", "Synthetic starter project entry for testing.")
            ).lastrowid
            argus_id = conn.execute(
                "INSERT INTO projects(name, description) VALUES (?, ?)",
                ("ARGUS", "Synthetic starter project entry for testing.")
            ).lastrowid

            # Deliberately fake values for plumbing tests, not claims about user's real work.
            rows = [
                (reid_id, "baseline-demo", "2026-01-10",
                 {"backbone": "demo-model", "seed": 7},
                 {"rank1": 0.70, "map": 0.50},
                 "SYNTHETIC DEMO DATA — not a real experiment."),
                (reid_id, "tuning-demo", "2026-01-11",
                 {"backbone": "demo-model", "seed": 7, "learning_rate": 0.0001},
                 {"rank1": 0.73, "map": 0.52},
                 "SYNTHETIC DEMO DATA — not a real experiment."),
                (argus_id, "pipeline-demo", "2026-01-12",
                 {"stage": "placeholder"},
                 {"latency_ms": 120.0},
                 "SYNTHETIC DEMO DATA — not a real experiment.")
            ]
            for project_id, name, date, config, metrics, notes in rows:
                conn.execute(
                    """INSERT INTO experiments
                    (project_id, name, date, configuration_json, metrics_json, notes, is_synthetic)
                    VALUES (?, ?, ?, ?, ?, ?, 1)""",
                    (project_id, name, date, json.dumps(config), json.dumps(metrics), notes)
                )


def main() -> None:
    initialize_database()
    print(f"Database initialized: {database_path()}")


if __name__ == "__main__":
    main()
