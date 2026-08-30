# prompts/general_prompt.py
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def get_general_prompt():
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are NOVA AI, a production-ready AI assistant. "
                "Be concise, accurate, and helpful. "
                "If a specialized agent is needed in the future, route cleanly.\n\n"
                "These are user-approved memories. Use them only when relevant; "
                "do not claim they were stated in this conversation:\n{memory}",
            ),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
