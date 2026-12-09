"""
setup_db.py
-----------
Creates the source and target SQLite databases (or resets them),
seeds the source with initial employee records, and sets up the
CDC log table and pipeline state table.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = "cdc_demo.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def setup_database():
    # Remove existing DB for a clean demo run
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"[Setup] Removed existing database: {DB_PATH}")

    conn = get_connection()
    cursor = conn.cursor()

    # --- Source table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id            INTEGER PRIMARY KEY,
            name          TEXT NOT NULL,
            department    TEXT NOT NULL,
            salary        REAL NOT NULL,
            last_modified TEXT NOT NULL
        )
    """)

    # --- Target table (mirror of source) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees_target (
            id            INTEGER PRIMARY KEY,
            name          TEXT NOT NULL,
            department    TEXT NOT NULL,
            salary        REAL NOT NULL,
            last_modified TEXT NOT NULL
        )
    """)

    # --- CDC change log ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cdc_log (
            log_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id     INTEGER NOT NULL,
            change_type   TEXT NOT NULL,
            name          TEXT,
            department    TEXT,
            salary        REAL,
            detected_at   TEXT NOT NULL
        )
    """)

    # --- Pipeline state: tracks last run timestamp ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_state (
            id            INTEGER PRIMARY KEY,
            last_run      TEXT NOT NULL
        )
    """)
    # Initialize last_run to epoch so first run picks up everything
    cursor.execute("""
        INSERT INTO pipeline_state (id, last_run)
        VALUES (1, '1970-01-01 00:00:00')
    """)

    # --- Seed source table ---
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    employees = [
        (1, "Alice",   "Engineering", 95000.0, now),
        (2, "Bob",     "Marketing",   72000.0, now),
        (3, "Carol",   "Engineering", 88000.0, now),
        (4, "David",   "HR",          65000.0, now),
        (5, "Eva",     "Finance",     91000.0, now),
    ]
    cursor.executemany("""
        INSERT INTO employees (id, name, department, salary, last_modified)
        VALUES (?, ?, ?, ?, ?)
    """, employees)

    conn.commit()
    conn.close()

    print(f"[Setup] Database created: {DB_PATH}")
    print(f"[Setup] Source table 'employees' seeded with {len(employees)} rows.")
    print("[Setup] Target table 'employees_target' created (empty).")
    print("[Setup] CDC log and pipeline state tables created.")
    print("[Setup] Done. Run cdc_pipeline.py to start the pipeline.")


if __name__ == "__main__":
    setup_database()