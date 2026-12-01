import asyncio
from pathlib import Path

from google.adk.events.event import Event
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from smartbuy.services.history import (
    PROJECT_ROOT,
    delete_session_feedback,
    get_agent_outputs,
    get_conversation_messages,
    get_database_path,
    get_pending_reviews,
    get_session_feedback,
    mark_feedback_reviewed,
    save_response_feedback,
)


def test_sqlite_session_service_persists_conversation_events(tmp_path) -> None:
    database_path = tmp_path / "sessions.sqlite3"

    async def save_and_load() -> list[dict[str, str]]:
        service = SqliteSessionService(db_path=str(database_path))
        session = await service.create_session(
            app_name="test_app", user_id="test_user", session_id="saved-session"
        )
        await service.append_event(
            session,
            Event(
                author="user",
                invocation_id="turn-1",
                content=types.Content(
                    role="user", parts=[types.Part(text="Find a laptop")]
                ),
            ),
        )
        await service.append_event(
            session,
            Event(
                author="product_research_agent",
                invocation_id="turn-1",
                content=types.Content(
                    role="model", parts=[types.Part(text="Found demo laptop options.")]
                ),
            ),
        )
        await service.append_event(
            session,
            Event(
                author="smartbuy_coordinator",
                invocation_id="turn-1",
                content=types.Content(
                    role="model", parts=[types.Part(text="Here are demo options.")]
                ),
            ),
        )

        reopened_service = SqliteSessionService(db_path=str(database_path))
        restored = await reopened_service.get_session(
            app_name="test_app",
            user_id="test_user",
            session_id="saved-session",
        )
        assert restored is not None
        assert get_agent_outputs(restored, "smartbuy_coordinator") == [
            {
                "invocation_id": "turn-1",
                "agent_name": "product_research_agent",
                "text": "Found demo laptop options.",
            }
        ]
        return get_conversation_messages(restored, "smartbuy_coordinator")

    assert asyncio.run(save_and_load()) == [
        {"role": "user", "content": "Find a laptop"},
        {"role": "assistant", "content": "Here are demo options."},
    ]


def test_relative_database_path_resolves_from_repository_root(monkeypatch) -> None:
    monkeypatch.setenv("SMARTBUY_DB_PATH", "relative-sessions.sqlite3")

    assert PROJECT_ROOT == Path(__file__).resolve().parents[1]
    assert get_database_path() == PROJECT_ROOT / "relative-sessions.sqlite3"


def test_human_feedback_is_persisted_reviewed_and_deleted(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setenv("SMARTBUY_DB_PATH", str(tmp_path / "feedback.sqlite3"))

    save_response_feedback(
        "session-1",
        "turn-1",
        "needs_improvement",
        "The comparison missed battery life.",
        requires_review=True,
    )

    assert get_session_feedback("session-1") == {
        "turn-1": {
            "rating": "needs_improvement",
            "comment": "The comparison missed battery life.",
            "requires_review": True,
            "reviewed": False,
        }
    }
    assert len(get_pending_reviews()) == 1
    assert mark_feedback_reviewed("session-1", "turn-1") is True
    assert mark_feedback_reviewed("session-1", "turn-1") is False
    assert get_pending_reviews() == []
    assert get_session_feedback("session-1")["turn-1"]["reviewed"] is True

    delete_session_feedback("session-1")
    assert get_session_feedback("session-1") == {}
