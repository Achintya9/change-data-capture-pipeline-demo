# Change Data Capture (CDC) Pipeline Demo

A simplified Change Data Capture pipeline built with Python and SQLite. This project demonstrates how to detect INSERT, UPDATE, and DELETE operations on a source database table and propagate those changes to a target table — a core pattern in data engineering and ETL workflows.

## What It Does

1. **Initializes** a source database with sample employee records
2. **Runs a CDC loop** that checks for new or modified rows using a `last_modified` timestamp
3. **Logs changes** (inserts and updates) to a `cdc_log` table
4. **Applies changes** to a target table, keeping it in sync with the source
5. **Simulates real changes** (inserts, updates) so you can watch the pipeline react

## Project Structure

```
cdc-pipeline-demo/
├── README.md
├── requirements.txt
├── setup_db.py        # Creates and seeds the source database
├── cdc_pipeline.py    # Core CDC logic: detect, log, and apply changes
└── simulate_changes.py # Simulates DML changes on the source table
```

## How to Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up the database

```bash
python setup_db.py
```

### 3. Run the CDC pipeline (in one terminal)

```bash
python cdc_pipeline.py
```

The pipeline polls every 5 seconds for changes.

### 4. Simulate changes (in another terminal)

```bash
python simulate_changes.py
```

Watch the CDC pipeline terminal detect and process each change.

## Key Concepts Demonstrated

- **Timestamp-based CDC**: Uses a `last_modified` column to identify changed rows
- **ETL pattern**: Extract changed rows → Transform/log → Load to target
- **SQLite**: Lightweight SQL database, no server required
- **Python scheduling**: Simple polling loop with configurable interval

## Sample Output

```
[CDC] Starting pipeline. Polling every 5 seconds...
[CDC] Last run: 1970-01-01 00:00:00
[CDC] Found 3 change(s) to process.
[CDC]   UPSERT -> id=1, name=Alice, dept=Engineering, salary=95000
[CDC]   UPSERT -> id=2, name=Bob, dept=Marketing, salary=72000
[CDC]   UPSERT -> id=3, name=Carol, dept=Engineering, salary=88000
[CDC] Applied 3 change(s) to target. Last run updated to 2024-01-15 10:00:05
[CDC] Sleeping 5 seconds...
[CDC] Found 1 change(s) to process.
[CDC]   UPSERT -> id=2, name=Bob, dept=Sales, salary=76000
[CDC] Applied 1 change(s) to target. Last run updated to 2024-01-15 10:00:12
```

## Requirements

- Python 3.8+
- No external services needed — everything runs locally with SQLite