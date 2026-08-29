#!/usr/bin/env python3
"""
verify_queries.py — Run queries.sql against the Rfam public database
using PyMySQL, so you can eyeball the results without fighting the
`mysql` CLI's missing mysql_native_password plugin.

This is a verification helper only — it is not part of the assignment
submission itself (the deliverable is queries.sql).

Usage:
    pip install pymysql
    python verify_queries.py
"""

import re
import sys

import pymysql

CONNECTION = dict(
    host="mysql-rfam-public.ebi.ac.uk",
    user="rfamro",
    port=4497,
    database="Rfam",
)


def load_statements(path: str) -> list[str]:
    """Read the .sql file and split it into individual statements."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # Strip full-line comments, then split on ';' to get each statement.
    text = re.sub(r"^--.*$", "", text, flags=re.MULTILINE)
    statements = [s.strip() for s in text.split(";") if s.strip()]
    return statements


def run_statement(cursor, statement: str) -> None:
    print("-" * 80)
    print(statement)
    print("-" * 80)
    cursor.execute(statement)
    rows = cursor.fetchall()
    if not rows:
        print("(no rows returned)\n")
        return

    columns = [desc[0] for desc in cursor.description]
    print(" | ".join(columns))
    for row in rows[:20]:  # cap output for readability
        print(" | ".join(str(v) for v in row))
    if len(rows) > 20:
        print(f"... ({len(rows)} rows total, showing first 20)")
    print()


def main():
    sql_path = sys.argv[1] if len(sys.argv) > 1 else "question2/queries.sql"
    statements = load_statements(sql_path)

    connection = pymysql.connect(**CONNECTION)
    try:
        with connection.cursor() as cursor:
            for statement in statements:
                run_statement(cursor, statement)
    finally:
        connection.close()


if __name__ == "__main__":
    main()