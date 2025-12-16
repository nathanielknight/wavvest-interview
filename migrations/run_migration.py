#!/usr/bin/env python3
"""Run SQLite migration to add filter columns to events table."""

import sqlite3
from pathlib import Path

# Database path - same as in server.py
DB_PATH = Path(__file__).parent.parent / "events.db"
MIGRATION_FILE = Path(__file__).parent / "001_add_filter_columns.sql"


def run_migration():
    """Execute the migration SQL file."""
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return

    print(f"Running migration on {DB_PATH}")

    with sqlite3.connect(DB_PATH) as conn:
        # Read migration file
        migration_sql = MIGRATION_FILE.read_text()

        # Execute migration
        try:
            conn.executescript(migration_sql)
            print("Migration completed successfully")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print("Migration already applied (columns already exist)")
            else:
                raise


if __name__ == "__main__":
    run_migration()
