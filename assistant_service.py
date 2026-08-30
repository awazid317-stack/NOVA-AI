"""Application service shared by NOVA AI's command-line and web interfaces."""

from __future__ import annotations

from uuid import uuid4

from langchain_core.messages import HumanMessage

from graph.graph import build_graph
from memory import MemoryStore


MEMORY_USER_ID = "default"


class NovaAssistant:
    """Coordinate conversation state and user-approved memories."""

    def __init__(self, memory: MemoryStore | None = None) -> None:
        self.app = build_graph()
        self.memory = memory or MemoryStore()

    @staticmethod
    def new_thread_id() -> str:
        return str(uuid4())

    def reply(self, message: str, thread_id: str) -> str:
        result = self.app.invoke(
            {
                "messages": [HumanMessage(content=message)],
                "memory": self.memory.context(MEMORY_USER_ID),
            },
            config={"configurable": {"thread_id": thread_id}},
        )
        return str(result["output"])

    def memories(self) -> list[str]:
        return self.memory.notes(MEMORY_USER_ID)

    def remember(self, note: str) -> bool:
        return self.memory.remember(MEMORY_USER_ID, note)

    def forget(self, note: str) -> list[str]:
        return self.memory.forget(MEMORY_USER_ID, note)
