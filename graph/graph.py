from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from graph.state import Graphstate
from agents.general_agent import general_agent


def build_graph():
    graph = StateGraph(Graphstate)
    graph.add_node("general_agent", general_agent)
    graph.add_edge(START, "general_agent")
    graph.add_edge("general_agent", END)

    # Stores one independent conversation history per thread_id.
    return graph.compile(checkpointer=InMemorySaver())
