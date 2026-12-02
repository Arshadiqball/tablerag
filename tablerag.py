"""tablerag — answer from tables and show the SQL."""
from __future__ import annotations

import re
import sqlite3

_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def run_select(tables: dict[str, list[dict]], sql: str) -> dict:
    statement = sql.strip()
    if not statement.lower().startswith("select"):
        raise ValueError("select only")
    if ";" in statement:
        raise ValueError("single statement only")
    connection = sqlite3.connect(":memory:")
    try:
        for name, rows in tables.items():
            if not _NAME.match(name):
                raise ValueError("bad table name")
            if not rows:
                raise ValueError("empty table")
            columns = list(rows[0])
            if not columns or any(not _NAME.match(column) for column in columns):
                raise ValueError("bad column name")
            column_sql = ", ".join(columns)
            connection.execute(f"create table {name} ({column_sql})")
            marks = ", ".join("?" for _ in columns)
            for row in rows:
                connection.execute(
                    f"insert into {name} values ({marks})",
                    [row[column] for column in columns],
                )
        cursor = connection.execute(statement)
        names = [item[0] for item in cursor.description]
        found = [dict(zip(names, row)) for row in cursor.fetchall()]
    finally:
        connection.close()
    return {"sql": statement, "rows": found}
