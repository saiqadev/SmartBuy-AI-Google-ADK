import asyncio
import os
import uuid
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.genai import types

from smartbuy.agents.coordinator import root_agent
from smartbuy.services.agent_response import (
    AgentNoOutputError,
    get_final_response_text,
)
from smartbuy.services.guardrails import get_guardrail_message
from smartbuy.services.history import (
    create_session_service,
    delete_session_feedback,
    get_agent_outputs,
    get_conversation_messages,
    get_pending_reviews,
    get_session_feedback,
    mark_feedback_reviewed,
    save_response_feedback,
)
from smartbuy.ui.components import (
    configure_page,
    report_service_error,
    show_welcome_state,
)

load_dotenv()
configure_page()


if not os.getenv("GOOGLE_API_KEY"):
    st.error("GOOGLE_API_KEY is missing. Copy .env.example to .env and add your AI Studio key.")
    st.stop()

APP_NAME = "smartbuy_ai"
USER_ID = "streamlit_user"

# Streamlit reruns the script on interaction; cache the long-lived ADK runtime.
@st.cache_resource
def get_runtime():
    service = create_session_service()
    return service, Runner(agent=root_agent, app_name=APP_NAME, session_service=service)

try:
    session_service, runner = get_runtime()
except Exception as exc:
    report_service_error("Starting the SmartBuy services", exc)
    st.stop()

if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex

if st.session_state.pop("reset_history_selection", False):
    st.session_state.history_selection = "Current conversation"


async def load_conversation(session_id: str) -> list[dict[str, str]]:
    existing = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=session_id
    )
    if existing is None:
        return []
    return get_conversation_messages(existing, root_agent.name)


async def load_agent_outputs(session_id: str) -> list[dict[str, str]]:
    existing = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=session_id
    )
    if existing is None:
        return []
    return get_agent_outputs(existing, root_agent.name)


async def list_saved_conversations() -> list[tuple[str, str]]:
    response = await session_service.list_sessions(
        app_name=APP_NAME, user_id=USER_ID
    )
    summaries = sorted(
        response.sessions,
        key=lambda session: session.last_update_time,
        reverse=True,
    )[:20]
    saved: list[tuple[str, str]] = []
    for summary in summaries:
        session = await session_service.get_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=summary.id
        )
        if session is None:
            continue
        messages = get_conversation_messages(session, root_agent.name)
        first_prompt = next(
            (message["content"] for message in messages if message["role"] == "user"),
            "Empty conversation",
        )
        title = " ".join(first_prompt.split())[:48]
        updated = datetime.fromtimestamp(summary.last_update_time).strftime(
            "%Y-%m-%d %H:%M"
        )
        saved.append((f"{title} · {updated} · {summary.id[:6]}", summary.id))
    return saved


async def ask_agent(prompt: str, session_id: str) -> str:
    existing = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=session_id
    )
    if existing is None:
        await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=session_id
        )
    return await get_final_response_text(
        runner.run_async(
            user_id=USER_ID,
            session_id=session_id,
            new_message=types.Content(role="user", parts=[types.Part(text=prompt)]),
        ),
        root_agent.name,
    )


try:
    st.session_state.messages = asyncio.run(
        load_conversation(st.session_state.session_id)
    )
    agent_outputs = asyncio.run(load_agent_outputs(st.session_state.session_id))
    saved_conversations = asyncio.run(list_saved_conversations())
    conversation_feedback = get_session_feedback(st.session_state.session_id)
    pending_reviews = get_pending_reviews()
except Exception as exc:
    report_service_error("Loading conversation history", exc)
    st.stop()

with st.sidebar:
    st.subheader("💬 Your conversations")
    st.caption("History is saved locally on this device.")
    labels = ["Current conversation", *(label for label, _ in saved_conversations)]
    sessions_by_label = {
        label: session_id for label, session_id in saved_conversations
    }
    selected = st.selectbox("Saved conversations", labels, key="history_selection")
    if selected != "Current conversation":
        selected_session_id = sessions_by_label[selected]
        if selected_session_id != st.session_state.session_id:
            st.session_state.session_id = selected_session_id
            st.rerun()
        if st.button("Delete selected conversation"):
            try:
                asyncio.run(
                    session_service.delete_session(
                        app_name=APP_NAME,
                        user_id=USER_ID,
                        session_id=selected_session_id,
                    )
                )
                delete_session_feedback(selected_session_id)
            except Exception as exc:
                report_service_error(
                    "Deleting the conversation",
                    exc,
                )
            else:
                st.session_state.session_id = uuid.uuid4().hex
                st.session_state.reset_history_selection = True
                st.rerun()
    if st.button("New conversation"):
        st.session_state.session_id = uuid.uuid4().hex
        st.session_state.reset_history_selection = True
        st.rerun()
    with st.expander(f"Human review queue ({len(pending_reviews)})"):
        for review in pending_reviews:
            review_messages = asyncio.run(load_conversation(review["session_id"]))
            try:
                response_index = int(review["response_id"])
                response_text = review_messages[response_index]["content"]
            except (ValueError, IndexError):
                response_text = "The original response is no longer available."
            st.markdown(f"**Rating:** {review['rating'].replace('_', ' ')}")
            if review["comment"]:
                st.write(review["comment"])
            with st.container(border=True):
                st.markdown(response_text)
            if st.button(
                "Mark reviewed",
                key=f"reviewed_{review['session_id']}_{review['response_id']}",
            ):
                try:
                    was_marked = mark_feedback_reviewed(
                        review["session_id"], review["response_id"]
                    )
                except Exception as exc:
                    report_service_error(
                        "Updating the review status",
                        exc,
                        allow_details=False,
                    )
                else:
                    if not was_marked:
                        st.warning("This review was already completed.")
                    st.rerun()
        if not pending_reviews:
            st.caption("All caught up. No responses need review.")
    with st.expander("About this demo"):
        st.write("Product names and prices are fictional, not live listings.")
        st.caption("Gemini requests use your Google AI Studio quota.")
        st.caption("Never enter passwords, payment information, or one-time codes.")

if not st.session_state.messages:
    show_welcome_state()

for message_index, item in enumerate(st.session_state.messages):
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item["role"] == "assistant":
            # The review queue uses this same ordered-message index to find the reply.
            response_id = str(message_index)
            previous_feedback = conversation_feedback.get(response_id)
            if previous_feedback:
                status = (
                    "Reviewed by a person"
                    if previous_feedback["reviewed"]
                    else (
                        "Flagged for human review"
                        if previous_feedback["requires_review"]
                        else "Feedback saved"
                    )
                )
                st.caption(
                    f"Your feedback: {previous_feedback['rating'].replace('_', ' ')} · {status}"
                )
                if previous_feedback["comment"]:
                    st.caption(f"Feedback: {previous_feedback['comment']}")
            else:
                rating_key = (
                    f"feedback_{st.session_state.session_id}_{response_id}"
                )
                rating = st.feedback(
                    "thumbs",
                    key=rating_key,
                )
                if rating == 1:
                    try:
                        save_response_feedback(
                            st.session_state.session_id,
                            response_id,
                            "helpful",
                        )
                    except Exception as exc:
                        report_service_error(
                            "Saving your feedback",
                            exc,
                        )
                    else:
                        st.rerun()
                elif rating == 0:
                    with st.form(f"feedback_form_{rating_key}"):
                        comment = st.text_area(
                            "What could be better? (optional)",
                            key=f"comment_{rating_key}",
                            max_chars=1000,
                            help="Please don't include passwords, payment details, or other sensitive information.",
                        )
                        requires_review = st.checkbox(
                            "Send this response to the human review queue",
                            value=True,
                            key=f"review_{rating_key}",
                        )
                        submitted = st.form_submit_button(
                            "Send feedback", use_container_width=True
                        )
                    if submitted:
                        try:
                            save_response_feedback(
                                session_id=st.session_state.session_id,
                                response_id=response_id,
                                rating="needs_improvement",
                                comment=comment,
                                requires_review=requires_review,
                            )
                        except Exception as exc:
                            report_service_error(
                                "Saving your feedback",
                                exc,
                            )
                        else:
                            st.success("Thanks. Your feedback has been saved.")
                            st.rerun()

if agent_outputs:
    with st.expander("Saved agent outputs"):
        for output in agent_outputs:
            st.markdown(f"**{output['agent_name'].replace('_', ' ').title()}**")
            st.markdown(output["text"])

chat_prompt = st.chat_input(
    "Tell me what you need, how you'll use it, and your PKR budget..."
)
prompt = chat_prompt or st.session_state.pop("suggested_prompt", None)
if prompt:
    prompt = prompt.strip()
    refusal = get_guardrail_message(prompt)
    if refusal:
        with st.chat_message("assistant"):
            st.warning(refusal)
    elif prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("SmartBuy is checking the demo catalogue..."):
                try:
                    answer = asyncio.run(
                        ask_agent(prompt, st.session_state.session_id)
                    )
                except AgentNoOutputError:
                    st.warning(
                        "The agent returned no text response. Check the configured "
                        "Gemini model and application logs, then try again."
                    )
                except Exception as exc:
                    report_service_error("Completing your request", exc)
                else:
                    st.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                    st.rerun()
