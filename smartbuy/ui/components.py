"""Reusable Streamlit page components."""

import logging
import uuid

import streamlit as st

logger = logging.getLogger(__name__)


def configure_page() -> None:
    """Set up the SmartBuy page styling, header, and demo status."""
    st.set_page_config(page_title="SmartBuy AI", page_icon="🛍️")
    st.markdown(
        """
        <style>
        .block-container { max-width: 920px; padding-top: 2rem; }
        [data-testid="stChatMessage"] {
            border: 1px solid rgba(128, 128, 128, 0.18);
            border-radius: 16px;
            padding: 1rem 1.1rem;
            margin-bottom: 0.8rem;
        }
        [data-testid="stChatInput"] { padding-top: 0.5rem; }
        [data-testid="stForm"] {
            border: 1px solid rgba(128, 128, 128, 0.18);
            border-radius: 12px;
            padding: 0.8rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    heading, status = st.columns([4, 1])
    with heading:
        st.title("🛍️ SmartBuy")
        st.caption("Your careful shopping research assistant for Pakistan")
    with status:
        st.write("")
        st.badge("DEMO CATALOGUE", color="orange")

    st.info(
        "Compare fictional product examples using your PKR budget. "
        "No live retailer listings or purchases.",
        icon="ℹ️",
    )


def report_service_error(
    action: str, exc: Exception, *, allow_details: bool = True
) -> None:
    """Log a service failure and show a useful, bounded diagnostic in the UI."""
    reference = uuid.uuid4().hex[:8]
    logger.exception("%s failed (reference=%s)", action, reference)
    st.error(f"{action} failed (`{type(exc).__name__}`). Reference: `{reference}`.")
    if allow_details:
        with st.expander("Technical details"):
            st.caption(
                "The message may include internal service details. "
                "Full traceback is available in the application logs."
            )
            st.code(f"{type(exc).__name__}: {exc}")


def show_welcome_state() -> None:
    """Display example prompts for a new conversation."""
    st.subheader("What are you shopping for?")
    st.write("Start with a category, what you’ll use it for, and your budget.")
    suggestions = [
        "Laptop for university under PKR 150,000",
        "Phone under PKR 60,000",
        "Headphones for online classes under PKR 12,000",
    ]
    suggestion_columns = st.columns(len(suggestions))
    for column, suggestion in zip(suggestion_columns, suggestions):
        with column:
            if st.button(suggestion, use_container_width=True):
                st.session_state.suggested_prompt = suggestion
                st.rerun()
