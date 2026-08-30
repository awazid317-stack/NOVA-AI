from uuid import uuid4

from langchain_core.messages import HumanMessage
from graph.graph import build_graph


def main():
    app = build_graph()
    config = {"configurable": {"thread_id": str(uuid4())}}
    print("NOVA AI: Hi! I am NOVA AI. Type 'clear' for a new chat or 'exit' to quit.")

    while True:
        user_input = input("you: ").strip()
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("NOVA AI: Goodbye!")
            break

        if user_input.lower() == "clear":
            config = {"configurable": {"thread_id": str(uuid4())}}
            print("NOVA AI: Conversation memory cleared.")
            continue

        if not user_input:
            continue

        result = app.invoke(
            {"messages": [HumanMessage(content=user_input)]}, config=config
        )
        print(f"NOVA AI: {result['output']}")


if __name__ == "__main__":
    main()
