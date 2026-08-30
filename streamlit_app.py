"""Streamlit interface for NOVA AI."""

from __future__ import annotations

import streamlit as st

from assistant_service import NovaAssistant

st.set_page_config(page_title="NOVA AI", page_icon="N", layout="wide")


def initialise() -> None:
    if "assistant" not in st.session_state:
        st.session_state.assistant = NovaAssistant()
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = st.session_state.assistant.new_thread_id()
    if "messages" not in st.session_state:
        st.session_state.messages = []


def new_chat() -> None:
    st.session_state.thread_id = st.session_state.assistant.new_thread_id()
    st.session_state.messages = []


initialise()
assistant: NovaAssistant = st.session_state.assistant

with st.sidebar:
    st.header("NOVA AI")
    st.button(
        "New chat", icon=":material/add:", use_container_width=True, on_click=new_chat
    )

    st.divider()
    st.subheader("Saved memories")
    with st.form("remember_form", clear_on_submit=True):
        note = st.text_input("Add a memory", placeholder="I prefer concise answers")
        submitted = st.form_submit_button("Remember", use_container_width=True)
    if submitted:
        if assistant.remember(note):
            st.success("Memory saved.")
        elif note.strip():
            st.info("That memory is already saved.")
        else:
            st.warning("Enter a memory first.")

    memories = assistant.memories()
    if memories:
        for index, memory in enumerate(memories):
            left, right = st.columns([8, 1])
            left.caption(memory)
            if right.button(
                "",
                icon=":material/delete:",
                key=f"forget_{index}",
                help="Forget memory",
            ):
                assistant.forget(memory)
                st.rerun()
    else:
        st.caption("No saved memories yet.")

st.title("NOVA AI")
st.caption("Your personal AI assistant")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Message NOVA AI"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = assistant.reply(prompt, st.session_state.thread_id)
            except Exception:
                response = "I couldn't generate a response. Check your model configuration and try again."
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
