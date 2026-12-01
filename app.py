import asyncio
import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from smartbuy.agent import root_agent

load_dotenv()
st.set_page_config(page_title="SmartBuy AI", page_icon="🛍️")
st.title("🛍️ SmartBuy AI")
st.caption("Agentic purchasing research · Pakistan · Fictional demo catalogue")

if not os.getenv("GOOGLE_API_KEY"):
    st.error("GOOGLE_API_KEY is missing. Copy .env.example to .env and add your AI Studio key.")
    st.stop()

APP_NAME = "smartbuy_ai"
USER_ID = "streamlit_user"

@st.cache_resource
def get_runtime():
    service = InMemorySessionService()
    return service, Runner(agent=root_agent, app_name=APP_NAME, session_service=service)

session_service, runner = get_runtime()

if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("Demo limitations")
    st.write("Product names and prices are fictional test data, not live store listings.")
    st.caption("Gemini requests use your Google AI Studio quota.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.session_id = uuid.uuid4().hex
        st.rerun()

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

async def ask_agent(prompt: str) -> str:
    sid = st.session_state.session_id
    existing = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=sid
    )
    if existing is None:
        await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=sid
        )
    answer = "I could not produce a response. Please try again."
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=sid,
        new_message=types.Content(role="user", parts=[types.Part(text=prompt)]),
    ):
        if event.is_final_response() and event.content and event.content.parts:
            pieces = [p.text for p in event.content.parts if getattr(p, "text", None)]
            if pieces:
                answer = "\n".join(pieces)
    return answer

if prompt := st.chat_input("What product do you need? Include your PKR budget."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("SmartBuy is checking the demo catalogue..."):
            try:
                answer = asyncio.run(ask_agent(prompt))
            except Exception as exc:
                answer = f"Error: `{type(exc).__name__}: {exc}`"
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
