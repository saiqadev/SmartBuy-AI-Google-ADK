"""Deterministic policy checks for SmartBuy requests."""

import re

from google.adk.agents.callback_context import CallbackContext
from google.genai import types

_CARD_NUMBER = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
_CVV = re.compile(
    r"\b(?:cvv|cvc|security\s+code)\s*(?::|=|-|\bis\b)?\s*\d{3,4}\b",
    re.IGNORECASE,
)
_SECRET = re.compile(
    r"\b(?:password|passcode|otp|one[- ]time(?:\s+password)?|verification code)"
    r"\s*(?::|=|\bis\b)\s*[^\s,;]{4,}",
    re.IGNORECASE,
)
_BANK_DETAILS = re.compile(
    r"\b(?:bank account|account number)\s*(?:is|:|=)?\s*\d[\d -]{7,33}\b"
    r"|\bIBAN\s*(?:is|:|=)?\s*[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b",
    re.IGNORECASE,
)
_PURCHASE_ACTION = re.compile(
    r"\b(?:place|submit|complete)\s+(?:an?\s+)?(?:purchase|order)\b"
    r"|\b(?:buy|purchase|order)\s+(?:this|that|it|the product|the item)"
    r"\s+(?:for me|on my behalf|now)\b"
    r"|\b(?:checkout|check out|pay)\s+(?:for me|on my behalf)\b",
    re.IGNORECASE,
)

SENSITIVE_DATA_MESSAGE = (
    "For your safety, don't share payment details, passwords, or one-time "
    "codes here. I can't process them. Please resend your request without "
    "that information."
)
PURCHASE_ACTION_MESSAGE = (
    "I can help compare products, but I can't place orders or make payments. "
    "Please complete any purchase yourself through the retailer."
)


def _passes_luhn(number: str) -> bool:
    digits = [int(character) for character in number if character.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    for index, digit in enumerate(reversed(digits)):
        if index % 2:
            # Luhn doubles every second digit from the right, excluding the check digit.
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def get_guardrail_message(prompt: str) -> str | None:
    """Return a refusal message for sensitive data or purchase execution."""
    has_sensitive_data = (
        _CVV.search(prompt) is not None
        or _SECRET.search(prompt) is not None
        or _BANK_DETAILS.search(prompt) is not None
        or any(_passes_luhn(match.group()) for match in _CARD_NUMBER.finditer(prompt))
    )
    if has_sensitive_data:
        return SENSITIVE_DATA_MESSAGE
    if _PURCHASE_ACTION.search(prompt):
        return PURCHASE_ACTION_MESSAGE
    return None


def enforce_request_guardrails(
    callback_context: CallbackContext,
) -> types.Content | None:
    """Block policy-violating requests before the coordinator calls the model."""
    user_content = callback_context.user_content
    if user_content is None:
        return None

    prompt = " ".join(
        part.text for part in (user_content.parts or []) if part.text
    )
    refusal = get_guardrail_message(prompt)
    if refusal is None:
        return None
    return types.Content(role="model", parts=[types.Part(text=refusal)])
