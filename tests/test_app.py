import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from unittest.mock import Mock

from google.adk.events.event import Event
from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types
from streamlit.testing.v1 import AppTest


def test_conversation_controls_reset_selection_without_widget_state_error(
    tmp_path, monkeypatch
) -> None:
    database_path = tmp_path / "sessions.sqlite3"
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key-not-used")
    monkeypatch.setenv("SMARTBUY_DB_PATH", str(database_path))

    async def create_saved_conversation() -> None:
        service = SqliteSessionService(db_path=str(database_path))
        session = await service.create_session(
            app_name="smartbuy_ai",
            user_id="streamlit_user",
            session_id="saved-session",
        )
        await service.append_event(
            session,
            Event(
                author="product_research_agent",
                invocation_id="saved-run",
                content=types.Content(
                    role="model",
                    parts=[types.Part(text="Found saved demo laptop options.")],
                ),
            ),
        )

    asyncio.run(create_saved_conversation())
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=15).run()
    assert not app.exception

    app = next(button for button in app.button if button.label == "New conversation")
    app = app.click().run()
    assert not app.exception
    assert app.selectbox[0].value == "Current conversation"

    saved_label = next(
        option for option in app.selectbox[0].options
        if option != "Current conversation"
    )
    app = app.selectbox[0].select(saved_label).run()
    assert not app.exception
    assert any(expander.label == "Saved agent outputs" for expander in app.expander)
    assert any(
        "Found saved demo laptop options." in markdown.value
        for markdown in app.markdown
    )

    delete_button = next(
        button for button in app.button
        if button.label == "Delete selected conversation"
    )
    app = delete_button.click().run()
    assert not app.exception
    assert app.selectbox[0].value == "Current conversation"

    async def empty_events(*events: Event) -> AsyncIterator[Event]:
        for event in events:
            yield event

    monkeypatch.setattr(
        Runner, "run_async", Mock(return_value=empty_events())
    )
    app = app.chat_input[0].set_value("Find a laptop under PKR 150000").run()

    assert not app.exception
    assert any(
        "The agent returned no text response" in warning.value
        for warning in app.warning
    )
