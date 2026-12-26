import sys
from pathlib import Path
import uuid
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import asyncio
import streamlit as st

from langchain_core.messages import HumanMessage, AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from app.agent.graph import build_agent

API_URL = "http://127.0.0.1:8000"
MCP_URL = f"{API_URL}/mcp"

st.set_page_config(
    page_title="Twiggy Genie",
    page_icon="🍃",
    layout="wide",
)

st.title("🍃 Twiggy Genie")
st.caption("Your AI-powered food ordering assistant")

# Session state
if "token" not in st.session_state:
    st.session_state.token = ""

if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "checkpointer" not in st.session_state:
    st.session_state.checkpointer = InMemorySaver()
# Sidebar authentication
with st.sidebar:
    st.header("Authentication")

    token_input = st.text_input(
        "Evaluation access token",
        type="password",
        value=st.session_state.token,
    )

    if st.button("Connect"):
        if token_input.strip():
            st.session_state.token = token_input.strip()
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.checkpointer = InMemorySaver()
            st.session_state.messages = []
            st.success("Token saved for this session.")
            st.rerun()
        else:
            st.error("Please enter a valid token.")

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

# Display previous conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("What would you like to eat?")

if user_input:
    if not st.session_state.token:
        st.warning("Connect using your evaluation token first.")
        st.stop()

    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Twiggy Genie is thinking..."):

            async def run_agent():
                agent = await build_agent(
                    mcp_url=MCP_URL,
                    access_token=st.session_state.token,
                    checkpointer=st.session_state.checkpointer,
                )

                result = await agent.ainvoke(
                    {
                        "messages": [
                            HumanMessage(content=user_input)
                        ]
                    },
                    config={
                        "configurable": {
                            "thread_id": st.session_state.thread_id
                        }
                    },
                )

                return result["messages"][-1].content

            try:
                answer = asyncio.run(run_agent())

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                })

            except Exception as error:
                st.error(f"Something went wrong: {error}")