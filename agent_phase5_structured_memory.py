from typing import TypedDict, List, Dict
from langchain_ollama import ChatOllama

class AgentState(TypedDict):
    messages: List[Dict[str, str]]

llm = ChatOllama(model="tinyllama")

def ai_node(state: AgentState) -> AgentState:
    response = llm.invoke(state["messages"])

    # Append assistant reply to message history
    updated_messages = state["messages"] + [
        {"role": "assistant", "content": response.content.strip()}
    ]

    return {
        "messages": updated_messages
    }

if __name__ == "__main__":
    state: AgentState = {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful AI assistant. Stay consistent and clear."
            }
        ]
    }

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        # Add user message
        state["messages"].append(
            {"role": "user", "content": user_input}
        )

        # Run AI node
        state = ai_node(state)

        # Print latest assistant message
        print("\nAssistant:", state["messages"][-1]["content"])