"""
AI Executive Assistant — SQLite Database

Meetings are now associated with a virtual_token so each agent
only sees its own history.
"""

import aiosqlite
import json
from datetime import datetime
from config import settings


DB_PATH = settings.DB_PATH


async def init_db():
    """Create the meetings table if it doesn't exist."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                virtual_token TEXT,
                transcript TEXT NOT NULL,
                summary TEXT,
                purpose TEXT,
                highlights TEXT,
                action_items TEXT,
                cancellations TEXT,
                sync_results TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        # Add virtual_token column if upgrading
        try:
            await db.execute("ALTER TABLE meetings ADD COLUMN virtual_token TEXT")
        except Exception:
            pass  # column already exists
        await db.commit()


async def save_meeting(transcript: str, analysis: dict, sync_results: dict, virtual_token: str = "") -> int:
    """Save a meeting analysis to the database. Returns the meeting ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO meetings (virtual_token, transcript, summary, purpose, highlights, action_items, cancellations, sync_results, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                virtual_token,
                transcript,
                analysis.get("summary", ""),
                analysis.get("purpose", ""),
                json.dumps(analysis.get("highlights", [])),
                json.dumps(analysis.get("action_items", [])),
                json.dumps(analysis.get("cancellations", [])),
                json.dumps(sync_results),
                datetime.utcnow().isoformat(),
            ),
        )
        await db.commit()
        return cursor.lastrowid


async def get_meeting(meeting_id: int) -> dict | None:
    """Get a single meeting by ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM meetings WHERE id = ?", (meeting_id,))
        row = await cursor.fetchone()
        if not row:
            return None
        return _row_to_dict(row)


async def get_meetings(limit: int = 20, offset: int = 0, virtual_token: str = "") -> list[dict]:
    """Get meeting history filtered by virtual_token."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        if virtual_token:
            cursor = await db.execute(
                "SELECT * FROM meetings WHERE virtual_token = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (virtual_token, limit, offset),
            )
        else:
            cursor = await db.execute(
                "SELECT * FROM meetings ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            )
        rows = await cursor.fetchall()
        return [_row_to_dict(row) for row in rows]


def _row_to_dict(row) -> dict:
    """Convert a database row to a dictionary with parsed JSON fields."""
    d = dict(row)
    for field in ("highlights", "action_items", "cancellations", "sync_results"):
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                pass
    return d
