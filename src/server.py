import sqlite3
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from contextlib import contextmanager

app = FastAPI()

# Database path - defaults to a local events.db file
DB_PATH = Path(__file__).parent.parent / "events.db"


@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


@app.get("/events")
async def get_events():
    """Get all events from the database, returning the body column as JSON."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT body FROM events")
            rows = cursor.fetchall()

            # Parse each body as JSON and return as a list
            events = []
            for row in rows:
                try:
                    events.append(json.loads(row["body"]))
                except json.JSONDecodeError:
                    # If body is not valid JSON, include it as-is
                    events.append(row["body"])

            return events
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.on_event("startup")
async def startup():
    """Ensure the events table exists on startup."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                body TEXT NOT NULL
            )
        """)
        conn.commit()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
