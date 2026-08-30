from typing_extensions import Annotated, TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class Graphstate(TypedDict):
    # `add_messages` appends new messages instead of replacing prior history.
    messages: Annotated[list[AnyMessage], add_messages]
    # User-approved facts supplied by the CLI for this turn.
    memory: str
    output: str
