import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "techassist.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    with get_connection() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_line TEXT NOT NULL,
            severity TEXT NOT NULL,
            problem TEXT NOT NULL,
            possible_cause TEXT NOT NULL,
            suggested_action TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")


def save_incident(log_line, severity, problem, cause, solution):
    """Save a unique log/severity incident while keeping older history intact."""
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO incidents (log_line, severity, problem, possible_cause, suggested_action)
               SELECT ?, ?, ?, ?, ? WHERE NOT EXISTS
               (SELECT 1 FROM incidents WHERE log_line = ? AND severity = ?)""",
            (log_line, severity, problem, cause, solution, log_line, severity),
        )


def get_incidents(limit=100, search="", severity="All"):
    clauses, values = [], []
    if search:
        clauses.append("(log_line LIKE ? OR problem LIKE ? OR possible_cause LIKE ? OR suggested_action LIKE ?)")
        pattern = f"%{search}%"
        values.extend([pattern] * 4)
    if severity != "All":
        clauses.append("severity = ?")
        values.append(severity)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    values.append(limit)
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT * FROM incidents {where} ORDER BY id DESC LIMIT ?", values
        ).fetchall()
        return [dict(row) for row in rows]
