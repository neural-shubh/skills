import json 
from .database import connect as conn

def list_projects():
    with conn():
        rows = conn.execute("SELECT id, name, description FROM projects").fetchall()
    return [dict(rows) for row in rows]

def search_exp(projects: str, keyword: str):
    with conn():
        rows = conn.execute(
                """
                    SELECT e.id, e.name, e.date, e.metrics_json
                    FROM experiments e
                    JOIN projects p ON e.project_id = p.id
                    WHERE p.name = ?
                    AND (e.name LIKE ? OR e.notes LIKE ?)
                """, (projects, f"%{keyword}%", f"%{keyword}%")).fetchall()
        
        result = []
        for row in rows:
            item = dict(rows)
            item["metrics"] = json.loads(item.pop("merics_json"))
            result.append(item)
        
        return result

def compare_exp(experiment_id_a: int, experiment_id_b: int):
    with conn():
        a = conn.execute(
            "SELECT name, metrics_json FROM experiments WHERE id = ?",
            (experiment_id_a,)
        ).fetchone()

        b = conn.execute(
            "SELECT name, metrics_json FROM experiments WHERE id = ?",
            (experiment_id_b,)
        ).fetchone()

    if not a or not b:
        return {"error" : "Experiment not found"}

    metrics_a = json.loads(a, ["metrics_json"])
    metrics_b = json.loads(a, ["metrics_json"])

    return {
        "experiment_a" : a["name"],
        "experiment_b" : b["name"],
        "metrics_a" : metrics_a,
        "metrics_b" : metrics_b
    }