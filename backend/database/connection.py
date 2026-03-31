import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

def get_conn() -> pyodbc.Connection:
    conn_str = (
        f"DRIVER={{{os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')}}};"
        f"SERVER={os.getenv('DB_SERVER', 'localhost')};"
        f"DATABASE={os.getenv('DB_NAME', 'ChessMonitor')};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str)


def fetch_one(sql: str, *params) -> dict | None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        row = cur.fetchone()
        if row is None:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))


def fetch_all(sql: str, *params) -> list[dict]:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def execute(sql: str, *params) -> None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        conn.commit()


def execute_scalar(sql: str, *params):
    """Run INSERT ... OUTPUT INSERTED.ID or SELECT SCOPE_IDENTITY()."""
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        row = cur.fetchone()
        conn.commit()
        return row[0] if row else None