"""
simulate_changes.py
-------------------
Simulates realistic DML changes on the source 'employees' table.
Run this in a separate terminal while cdc_pipeline.py is running
to watch the CDC pipeline detect and process each change.

Changes are applied with a delay so you can observe them one by one.
"""

import sqlite3
import time
from datetime import datetime

DB_PATH = "cdc_demo.db"
DELAY = 7  # seconds between changes (longer than poll interval)


def get_connection():
    return sqlite3.connect(DB_PATH)


def now():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def update_employee(conn, emp_id, **kwargs):
    """Update fields on an employee and bump last_modified."""
    kwargs["last_modified"] = now()
    kwargs["id"] = emp_id
    set_clause = ", ".join(f"{k} = :{k}" for k in kwargs if k != "id")
    sql = f"UPDATE employees SET {set_clause} WHERE id = :id"
    conn.execute(sql, kwargs)
    conn.commit()


def insert_employee(conn, emp_id, name, department, salary):
    """Insert a new employee record."""
    conn.execute("""
        INSERT OR REPLACE INTO employees (id, name, department, salary, last_modified)
        VALUES (?, ?, ?, ?, ?)
    """, (emp_id, name, department, salary, now()))
    conn.commit()


def print_source_state(conn):
    """Print current state of the source table."""
    cursor = conn.execute("SELECT * FROM employees ORDER BY id")
    rows = cursor.fetchall()
    print("\n[Simulate] --- Current source table state ---")
    print(f"{'ID':<4} {'Name':<10} {'Department':<15} {'Salary':<10} {'Last Modified'}")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<4} {r[1]:<10} {r[2]:<15} {r[3]:<10} {r[4]}")
    print()


def run_simulation():
    print("[Simulate] Starting simulation. Changes will be made every "
          f"{DELAY} seconds.\n")

    conn = get_connection()
    print_source_state(conn)

    # --- Change 1: Salary raise for Alice ---
    print("[Simulate] Change 1: Giving Alice a salary raise (95000 -> 102000)...")
    update_employee(conn, emp_id=1, salary=102000.0)
    print("[Simulate] Done. Waiting for CDC to pick it up...")
    time.sleep(DELAY)

    # --- Change 2: Bob changes department ---
    print("[Simulate] Change 2: Bob transfers from Marketing to Sales...")
    update_employee(conn, emp_id=2, department="Sales", salary=76000.0)
    print("[Simulate] Done. Waiting...")
    time.sleep(DELAY)

    # --- Change 3: New hire ---
    print("[Simulate] Change 3: New hire — Frank joins the Data team...")
    insert_employee(conn, emp_id=6, name="Frank", department="Data", salary=99000.0)
    print("[Simulate] Done. Waiting...")
    time.sleep(DELAY)

    # --- Change 4: Carol gets promoted ---
    print("[Simulate] Change 4: Carol promoted to Principal Engineer (salary bump)...")
    update_employee(conn, emp_id=3, salary=115000.0, department="Engineering")
    print("[Simulate] Done. Waiting...")
    time.sleep(DELAY)

    # --- Change 5: Another new hire ---
    print("[Simulate] Change 5: New hire — Grace joins HR...")
    insert_employee(conn, emp_id=7, name="Grace", department="HR", salary=68000.0)
    print("[Simulate] Done. Waiting...")
    time.sleep(DELAY)

    print_source_state(conn)
    conn.close()

    print("[Simulate] All changes applied. Check the CDC pipeline output and cdc_log table.")
    print("[Simulate] To inspect the logs, run:")
    print("  python -c \"import sqlite3; conn=sqlite3.connect('cdc_demo.db'); "
          "[print(r) for r in conn.execute('SELECT * FROM cdc_log').fetchall()]\"")


if __name__ == "__main__":
    try:
        run_simulation()
    except KeyboardInterrupt:
        print("\n[Simulate] Simulation stopped.")
    except sqlite3.OperationalError as e:
        print(f"[Simulate] Error: {e}")
        print("[Simulate] Have you run setup_db.py first