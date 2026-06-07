"""
MCP SQL Analytics Server
Gives Claude the ability to query any SQLite database.
"""
import sqlite3
import csv
import io
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("SQL Analytics")

DB_PATH = os.environ.get("DB_PATH", "sample.db")


def _connect() -> sqlite3.Connection:
    if not Path(DB_PATH).exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}\n"
            "Run `python seed.py` to create sample.db, or set DB_PATH to your database."
        )
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@mcp.tool()
def list_tables() -> str:
    """List every table in the database."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    if not rows:
        return "No tables found."
    return "Tables:\n" + "\n".join(f"  - {r['name']}" for r in rows)


@mcp.tool()
def describe_table(table_name: str) -> str:
    """Show the columns, types, and constraints for a table."""
    with _connect() as conn:
        info = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        fks = conn.execute(f"PRAGMA foreign_key_list({table_name})").fetchall()

    if not info:
        return f"Table '{table_name}' not found."

    lines = [f"Table: {table_name}", "", "Columns:"]
    for col in info:
        pk = " [PK]" if col["pk"] else ""
        nn = " NOT NULL" if col["notnull"] else ""
        default = f" DEFAULT {col['dflt_value']}" if col["dflt_value"] else ""
        lines.append(f"  {col['name']}  {col['type']}{pk}{nn}{default}")

    if fks:
        lines.append("\nForeign Keys:")
        for fk in fks:
            lines.append(f"  {fk['from']} → {fk['table']}({fk['to']})")

    return "\n".join(lines)


@mcp.tool()
def query(sql: str) -> str:
    """
    Run a SQL SELECT query and return results as a markdown table.
    Only SELECT statements are allowed — no data modifications.
    """
    sql_stripped = sql.strip().upper()
    if not sql_stripped.startswith("SELECT") and not sql_stripped.startswith("WITH"):
        return "Only SELECT (or WITH … SELECT) queries are permitted."

    with _connect() as conn:
        try:
            rows = conn.execute(sql).fetchall()
        except sqlite3.Error as e:
            return f"SQL error: {e}"

    if not rows:
        return "Query returned no rows."

    columns = rows[0].keys()
    header = " | ".join(columns)
    sep = " | ".join("---" for _ in columns)
    data_rows = [" | ".join(str(r[c]) for c in columns) for r in rows]

    result = f"| {header} |\n| {sep} |\n"
    result += "\n".join(f"| {row} |" for row in data_rows)
    result += f"\n\n_{len(rows)} row(s) returned._"
    return result


@mcp.tool()
def sample_data(table_name: str, limit: int = 5) -> str:
    """Return the first N rows of a table (default 5)."""
    return query(f"SELECT * FROM {table_name} LIMIT {limit}")


@mcp.tool()
def summarize_table(table_name: str) -> str:
    """
    Return a quick statistical profile of a table:
    row count, column count, and per-column null count.
    """
    with _connect() as conn:
        info = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        if not info:
            return f"Table '{table_name}' not found."

        total = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        columns = [col["name"] for col in info]

        null_counts = {}
        for col in columns:
            n = conn.execute(
                f"SELECT COUNT(*) FROM {table_name} WHERE {col} IS NULL"
            ).fetchone()[0]
            null_counts[col] = n

    lines = [
        f"Table: {table_name}",
        f"Rows:  {total:,}",
        f"Cols:  {len(columns)}",
        "",
        "Null counts per column:",
    ]
    for col, nulls in null_counts.items():
        pct = (nulls / total * 100) if total else 0
        lines.append(f"  {col}: {nulls} nulls ({pct:.1f}%)")

    return "\n".join(lines)


@mcp.tool()
def load_csv(file_path: str, table_name: str) -> str:
    """
    Load a CSV file into the database as a new table.
    Column types are inferred automatically.
    Existing table with the same name will be replaced.
    """
    path = Path(file_path)
    if not path.exists():
        return f"File not found: {file_path}"
    if not file_path.lower().endswith(".csv"):
        return "Only .csv files are supported."

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        columns = reader.fieldnames or []

    if not rows:
        return "CSV file is empty."

    with _connect() as conn:
        col_defs = ", ".join(f'"{c}" TEXT' for c in columns)
        conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
        conn.execute(f'CREATE TABLE "{table_name}" ({col_defs})')
        placeholders = ", ".join("?" for _ in columns)
        conn.executemany(
            f'INSERT INTO "{table_name}" VALUES ({placeholders})',
            [[r[c] for c in columns] for r in rows],
        )
        conn.commit()

    return (
        f"Loaded {len(rows):,} rows into table '{table_name}' "
        f"with columns: {', '.join(columns)}"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
