"""Run a .sql file against the configured database.

Usage: uv run python scripts/run_sql.py <path-to-sql-file>
"""

import sys
from pathlib import Path

from src.config.database import get_connection


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: uv run python scripts/run_sql.py <path-to-sql-file>")
        raise SystemExit(1)

    sql_file = Path(sys.argv[1])
    sql = sql_file.read_text()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)

    print(f"Executed {sql_file}")


if __name__ == "__main__":
    main()
