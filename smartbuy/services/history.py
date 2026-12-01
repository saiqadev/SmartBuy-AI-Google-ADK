"""SQLite-backed ADK conversation history."""

from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
from typing import Literal

from google.adk.sessions import Session
from google.adk.sessions.sqlite_session_service import SqliteSessionService

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_database_path() -> Path:
    """Resolve the configured SQLite database path and create its parent."""
    configured_path = os.getenv("SMARTBUY_DB_PATH")
    if configured_path:
        database_path = Path(configured_path).expanduser()
        if not database_path.is_absolute():
            database_path = PROJECT_ROOT / database_path
        database_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        data_directory = PROJECT_ROOT / ".data"
        data_directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        if os.name == "posix":
            data_directory.chmod(0o700)
        database_path = data_directory / "sessions.sqlite3"
    return database_path


def create_session_service() -> SqliteSessionService:
    """Create the persistent session service using the configured database path."""
    return SqliteSessionService(db_path=str(get_database_path()))


def _connect_feedback_database() -> sqlite3.Connection:
    connection = sqlite3.connect(get_database_path())
    # Keep human feedback in its own table alongside ADK's persisted session events.
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS response_feedback (
            session_id TEXT NOT NULL,
            response_id TEXT NOT NULL,
            rating TEXT NOT NULL CHECK (rating IN ('helpful', 'needs_improvement')),
            comment TEXT NOT NULL DEFAULT '',
            requires_review INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL,
            reviewed_at TEXT,
            PRIMARY KEY (session_id, response_id)
        )
        """
    )
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(response_feedback)")
    }
    if "reviewed_at" not in columns:
        # Older local databases need this field to distinguish pending reviews.
        connection.execute("ALTER TABLE response_feedback ADD COLUMN reviewed_at TEXT")
    return connection


def save_response_feedback(
    session_id: str,
    response_id: str,
    rating: Literal["helpful", "needs_improvement"],
    comment: str = "",
    requires_review: bool = False,
) -> None:
    """Persist human feedback for a response, including an optional review flag."""
    with _connect_feedback_database() as connection:
        connection.execute(
            """
            INSERT INTO response_feedback (
                session_id, response_id, rating, comment, requires_review, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id, response_id) DO UPDATE SET
                rating = excluded.rating,
                comment = excluded.comment,
                requires_review = excluded.requires_review,
                updated_at = excluded.updated_at,
                reviewed_at = NULL
            """,
            (
                session_id,
                response_id,
                rating,
                comment.strip(),
                int(requires_review),
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_session_feedback(session_id: str) -> dict[str, dict[str, str | bool]]:
    """Return previously submitted feedback keyed by response ID."""
    with _connect_feedback_database() as connection:
        rows = connection.execute(
            """
            SELECT response_id, rating, comment, requires_review, reviewed_at
            FROM response_feedback
            WHERE session_id = ?
            """,
            (session_id,),
        ).fetchall()
    return {
        response_id: {
            "rating": rating,
            "comment": comment,
            "requires_review": bool(requires_review),
            "reviewed": reviewed_at is not None,
        }
        for response_id, rating, comment, requires_review, reviewed_at in rows
    }


def delete_session_feedback(session_id: str) -> None:
    """Delete local feedback associated with a deleted conversation."""
    with _connect_feedback_database() as connection:
        connection.execute(
            "DELETE FROM response_feedback WHERE session_id = ?", (session_id,)
        )


def get_pending_reviews() -> list[dict[str, str]]:
    """Return feedback explicitly flagged for a human review."""
    with _connect_feedback_database() as connection:
        rows = connection.execute(
            """
            SELECT session_id, response_id, rating, comment, updated_at
            FROM response_feedback
            WHERE requires_review = 1 AND reviewed_at IS NULL
            ORDER BY updated_at ASC
            """
        ).fetchall()
    return [
        {
            "session_id": session_id,
            "response_id": response_id,
            "rating": rating,
            "comment": comment,
            "updated_at": updated_at,
        }
        for session_id, response_id, rating, comment, updated_at in rows
    ]


def mark_feedback_reviewed(session_id: str, response_id: str) -> bool:
    """Mark a flagged response as reviewed by a person."""
    with _connect_feedback_database() as connection:
        cursor = connection.execute(
            """
            UPDATE response_feedback
            SET reviewed_at = ?
            WHERE session_id = ?
              AND response_id = ?
              AND requires_review = 1
              AND reviewed_at IS NULL
            """,
            (datetime.now(timezone.utc).isoformat(), session_id, response_id),
        )
    return cursor.rowcount == 1


def get_conversation_messages(
    session: Session, assistant_name: str
) -> list[dict[str, str]]:
    """Extract user turns and final coordinator replies from an ADK session."""
    messages: list[dict[str, str]] = []
    for event in session.events:
        if event.content is None:
            continue
        text = "\n".join(
            part.text for part in (event.content.parts or []) if part.text
        )
        if not text:
            continue
        if event.author == "user":
            messages.append({"role": "user", "content": text})
        elif event.author == assistant_name and event.is_final_response():
            messages.append({"role": "assistant", "content": text})
    return messages


def get_agent_outputs(session: Session, coordinator_name: str) -> list[dict[str, str]]:
    """Extract final subagent text events already persisted in the ADK session."""
    outputs: list[dict[str, str]] = []
    for event in session.events:
        if (
            event.author in {"user", coordinator_name}
            or not event.is_final_response()
            or event.content is None
        ):
            continue
        text = "\n".join(
            part.text
            for part in (event.content.parts or [])
            if part.text and part.text.strip()
        ).strip()
        if text:
            outputs.append(
                {
                    "invocation_id": event.invocation_id,
                    "agent_name": event.author,
                    "text": text,
                }
            )
    return outputs
