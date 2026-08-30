from llm import get_llm
from prompts import get_general_prompt

llm = get_llm()
prompt = get_general_prompt()
chain = prompt | llm


def general_agent(state: dict):
    response = chain.invoke(
        {"messages": state["messages"], "memory": state.get("memory", "")}
    )
    return {"messages": [response], "output": response.content}
