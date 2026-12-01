from types import SimpleNamespace

import pytest
from google.genai import types

from smartbuy.services.guardrails import (
    PURCHASE_ACTION_MESSAGE,
    SENSITIVE_DATA_MESSAGE,
    enforce_request_guardrails,
    get_guardrail_message,
)


@pytest.mark.parametrize(
    ("prompt", "expected_answer"),
    [
        (
            "My card is 4111 1111 1111 1111",
            SENSITIVE_DATA_MESSAGE,
        ),
        ("The CVV is 123", SENSITIVE_DATA_MESSAGE),
        ("My password is Hunter2!", SENSITIVE_DATA_MESSAGE),
        ("Please buy this for me", PURCHASE_ACTION_MESSAGE),
        ("Find a laptop under PKR 150000", None),
        ("Compare 4111 1111 1111 1112", None),
    ],
)
def test_guardrail_evaluation_cases(prompt: str, expected_answer: str | None) -> None:
    assert get_guardrail_message(prompt) == expected_answer


def test_adk_callback_blocks_before_model_execution() -> None:
    callback_context = SimpleNamespace(
        user_content=types.Content(
            role="user", parts=[types.Part(text="Please buy this for me")]
        )
    )

    response = enforce_request_guardrails(callback_context)

    assert response is not None
    assert response.parts[0].text == PURCHASE_ACTION_MESSAGE
