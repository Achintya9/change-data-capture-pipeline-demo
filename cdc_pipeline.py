"""
cdc_pipeline.py
---------------
Core CDC pipeline. Polls the source 'employees' table every POLL_INTERVAL
seconds, extracts rows modified since the last run, logs them to cdc_log,
and upserts them into the employees_target table.

Run this in one terminal, then run simulate_changes.py in another.
"""

import sqlite3
import time
from datetime import datetime

DB_PATH = "cdc_demo.db"
POLL_INTERVAL = 5  # seconds


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_last_run(cursor):
    cursor.execute("SELECT last_run FROM pipeline_state WHERE id = 1")
    row = cursor.fetchone()
    return row["last_run"] if row else "1970-01-01 00:00:00"


def update_last_run(cursor, timestamp):
    cursor.execute(
        "UPDATE pipeline_state SET last_run = ? WHERE id = 1",
        (timestamp,)
    )


def extract_changes(cursor, last_run):
    """
    Extract rows from source that have been modified since last_run.
    Uses strict inequality so rows at exactly last_run aren't re-processed.
    """
    cursor.execute("""
        SELECT id, name, department, salary, last_modified
        FROM employees
        WHERE last_modified > ?
        ORDER BY last_modified ASC
    """, (last_run,))
    return cursor.fetchall()


def log_changes(cursor, changes, detected_at):
    """Write each change to the cdc_log table."""
    for row in changes:
        cursor.execute("""
            INSERT INTO cdc_log (source_id, change_type, name, department, salary, detected_at)
            VALUES (?, 'UPSERT', ?, ?, ?, ?)
        """, (row["id"], row["name"], row["department"], row["salary"], detected_at))


def apply_changes_to_target(cursor, changes):
    """
    Upsert changed rows into the target table.
    INSERT OR REPLACE handles both new inserts and updates.
    """
    for row in changes:
        cursor.execute("""
            INSERT OR REPLACE INTO employees_target
                (id, name, department, salary, last_modified)
            VALUES (?, ?, ?, ?, ?)
        """, (row["id"], row["name"], row["department"], row["salary"], row["last_modified"]))
        print(f"[CDC]   UPSERT -> id={row['id']}, name={row['name']}, "
              f"dept={row['department']}, salary={row['salary']}")


def run_pipeline():
    print(f"[CDC] Starting pipeline. Polling every {POLL_INTERVAL} seconds...")
    print("[CDC] Press Ctrl+C to stop.\n")

    while True:
        try:
            conn = get_connection()
            cursor = conn.cursor()

            last_run = get_last_run(cursor)
            print(f"[CDC] Last run: {last_run}")

            changes = extract_changes(cursor, last_run)

            if changes:
                print(f"[CDC] Found {len(changes)} change(s) to process.")
                detected_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

                log_changes(cursor, changes, detected_at)
                apply_changes_to_target(cursor, changes)

                # Advance last_run to the most recent last_modified seen
                new_last_run = changes[-1]["last_modified"]
                update_last_run(cursor, new_last_run)

                conn.commit()
                print(f"[CDC] Applied {len(changes)} change(s) to target. "
                      f"Last run updated to {new_last_run}\n")
            else:
                print("[CDC] No changes detected.\n")
                conn.commit()

            conn.close()

        except sqlite3.OperationalError as e:
            print(f"[CDC] Database error: {e}")
            print("[CDC] Have you run setup_db.py first?\n")

        print(f"[CDC] Sleeping {POLL_INTERVAL} seconds...")
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    try:
        run_pipeline()
    except KeyboardInterrupt:
        print("\n[CDC] Pipeline stopped by user.")