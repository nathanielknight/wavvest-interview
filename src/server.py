import json
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, Column, String, Text, select
from sqlalchemy.orm import declarative_base, sessionmaker
from contextlib import contextmanager

app = FastAPI()

# Database path - defaults to a local events.db file
DB_PATH = Path(__file__).parent.parent / "events.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Event(Base):
    """SQLAlchemy model for the events table."""
    __tablename__ = "events"

    body = Column(Text, nullable=False, primary_key=True)
    ts = Column(String)
    investorId = Column(String)
    eventType = Column(String)


@contextmanager
def get_db_session():
    """Context manager for database sessions."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@app.get("/events")
async def get_events(
    after: Optional[str] = Query(None, description="Filter events after this timestamp"),
    before: Optional[str] = Query(None, description="Filter events before this timestamp"),
    investorId: Optional[str] = Query(None, description="Filter events by investor ID"),
    eventType: Optional[str] = Query(None, description="Filter events by type"),
):
    """Get all events from the database, returning the body column as JSON."""
    try:
        with get_db_session() as session:
            # Build query using SQLAlchemy - filters are applied at the database level
            query = session.query(Event)

            if after:
                query = query.1(Event.ts > after)
            if before:
                query = query.filter(Event.ts < before)
            if investorId:
                query = query.filter(Event.investorId == investorId)
            if eventType:
                query = query.filter(Event.eventType == eventType)

            results = query.all()

            # Parse each body as JSON and return as a list
            events = []
            for event in results:
                try:
                    events.append(json.loads(event.body))
                except json.JSONDecodeError:
                    # If body is not valid JSON, include it as-is
                    events.append(event.body)

            return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.on_event("startup")
async def startup():
    """Ensure the events table exists on startup."""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
