"""Helpers for extracting user-facing responses from ADK event streams."""

from collections.abc import AsyncIterable

from google.adk.events.event import Event


class AgentNoOutputError(RuntimeError):
    """Raised when the agent completes without a final text response."""


class AgentResponseError(RuntimeError):
    """Raised when ADK reports a model error in the event stream."""


async def get_final_response_text(
    events: AsyncIterable[Event], coordinator_name: str
) -> str:
    """Prefer coordinator text, falling back to the latest final specialist text."""
    latest_specialist_response: str | None = None
    async for event in events:
        if event.error_code or event.error_message:
            details = ": ".join(
                detail
                for detail in (event.error_code, event.error_message)
                if detail
            )
            raise AgentResponseError(f"ADK reported a model error: {details}")
        if (
            event.author == "user"
            or not event.is_final_response()
            or event.content is None
        ):
            continue
        pieces = [
            part.text
            for part in (event.content.parts or [])
            if part.text and part.text.strip()
        ]
        response = "\n".join(pieces).strip()
        if response:
            if event.author == coordinator_name:
                return response
            latest_specialist_response = response
    if latest_specialist_response:
        return latest_specialist_response
    raise AgentNoOutputError("The agent completed without a final text response.")
