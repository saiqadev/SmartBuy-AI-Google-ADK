import asyncio

import pytest
from google.adk.events.event import Event
from google.genai import types

from smartbuy.services.agent_response import (
    AgentNoOutputError,
    AgentResponseError,
    get_final_response_text,
)


async def event_stream(*events: Event):
    for event in events:
        yield event


def test_extracts_text_from_final_coordinator_event() -> None:
    event = Event(
        author="smartbuy_coordinator",
        invocation_id="test",
        content=types.Content(
            role="model", parts=[types.Part(text="Here are demo options.")]
        ),
    )

    response = asyncio.run(
        get_final_response_text(event_stream(event), "smartbuy_coordinator")
    )

    assert response == "Here are demo options."


def test_ignores_subagent_final_output_when_selecting_user_response() -> None:
    subagent_event = Event(
        author="product_research_agent",
        invocation_id="test",
        content=types.Content(role="model", parts=[types.Part(text="Research data.")]),
    )
    coordinator_event = Event(
        author="smartbuy_coordinator",
        invocation_id="test",
        content=types.Content(
            role="model", parts=[types.Part(text="Here are recommendations.")]
        ),
    )

    response = asyncio.run(
        get_final_response_text(
            event_stream(subagent_event, coordinator_event),
            "smartbuy_coordinator",
        )
    )

    assert response == "Here are recommendations."


def test_uses_final_specialist_output_when_coordinator_has_no_text() -> None:
    event = Event(
        author="recommendation_agent",
        invocation_id="test",
        content=types.Content(
            role="model", parts=[types.Part(text="StudyBook fits your budget.")]
        ),
    )

    response = asyncio.run(
        get_final_response_text(
            event_stream(event), "smartbuy_coordinator"
        )
    )

    assert response == "StudyBook fits your budget."


def test_surfaces_adk_model_error_instead_of_reporting_missing_text() -> None:
    event = Event(
        author="smartbuy_coordinator",
        invocation_id="test",
        error_code="NOT_FOUND",
        error_message="Configured model is unavailable.",
    )

    with pytest.raises(
        AgentResponseError,
        match="NOT_FOUND: Configured model is unavailable",
    ):
        asyncio.run(
            get_final_response_text(event_stream(event), "smartbuy_coordinator")
        )


@pytest.mark.parametrize(
    "events",
    [
        (),
        (
            Event(
                author="smartbuy_coordinator",
                invocation_id="test",
                content=types.Content(role="model", parts=[]),
            ),
        ),
        (
            Event(
                author="smartbuy_coordinator",
                invocation_id="test",
                content=types.Content(
                    role="model", parts=[types.Part(text="  \n ")]
                ),
            ),
        ),
    ],
)
def test_raises_when_agent_has_no_final_text(events: tuple[Event, ...]) -> None:
    with pytest.raises(AgentNoOutputError, match="without a final text response"):
        asyncio.run(
            get_final_response_text(event_stream(*events), "smartbuy_coordinator")
        )
