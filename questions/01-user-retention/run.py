#!/usr/bin/env python3
"""Day01 新用户 7 日留存 — 一键建库、灌数、跑题、输出结果。"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "day01.db"


def read_sql(name: str) -> str:
    return (DATA_DIR / name).read_text(encoding="utf-8")


def run_sqlite() -> list[tuple]:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(read_sql("01_ddl.sql"))
        conn.executescript(read_sql("02_seed.sql"))
        conn.commit()

        user_cnt = conn.execute("SELECT COUNT(*) FROM dim_user").fetchone()[0]
        active_cnt = conn.execute("SELECT COUNT(*) FROM dwd_user_active_di").fetchone()[0]
        print(f"[setup] SQLite DB: {DB_PATH}")
        print(f"[setup] dim_user rows: {user_cnt}, dwd_user_active_di rows: {active_cnt}")

        cur = conn.execute(read_sql("03_solution_sqlite.sql"))
        rows = cur.fetchall()
        return [tuple(row) for row in rows]
    finally:
        conn.close()


def print_table(rows: list[tuple]) -> None:
    headers = (
        "register_date",
        "register_uv",
        "d1_retained_uv",
        "d1_retention_rate",
        "d7_retained_uv",
        "d7_retention_rate",
    )
    widths = [max(len(str(row[i])) for row in rows + [headers]) for i in range(len(headers))]

    def fmt_row(cols: tuple) -> str:
        return " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(cols))

    print("\n[result] D1 / D7 retention by register_date")
    print(fmt_row(headers))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(fmt_row(row))


def main() -> int:
    try:
        rows = run_sqlite()
    except Exception as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    if not rows:
        print("[error] query returned no rows", file=sys.stderr)
        return 1

    print_table(rows)
    print("\n[ok] closed loop finished successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
