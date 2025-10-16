# booking_db.py
import sqlalchemy
from databases import Database
import datetime
from typing import List, Dict, Any

DATABASE_URL = "sqlite:///./bookings.db"

meta = sqlalchemy.MetaData()
bookings = sqlalchemy.Table(
    "bookings", meta,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("user_name", sqlalchemy.String),
    sqlalchemy.Column("service_type", sqlalchemy.String),
    sqlalchemy.Column("scheduled_at", sqlalchemy.DateTime),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, default=datetime.datetime.utcnow),
    sqlalchemy.Column("notes", sqlalchemy.String, nullable=True),
)

engine = sqlalchemy.create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
meta.create_all(engine)
db = Database(DATABASE_URL)

async def init_db():
    if not db.is_connected:
        await db.connect()

async def close_db():
    if db.is_connected:
        await db.disconnect()

async def create_booking(user_name: str, service_type: str, scheduled_at: datetime.datetime, notes: str = None):
    query = bookings.insert().values(
        user_name=user_name,
        service_type=service_type,
        scheduled_at=scheduled_at,
        created_at=datetime.datetime.utcnow(),
        notes=notes
    )
    booking_id = await db.execute(query)
    return booking_id

async def list_bookings(limit: int = 50):
    query = bookings.select().limit(limit)
    rows = await db.fetch_all(query)
    return [dict(r) for r in rows]
