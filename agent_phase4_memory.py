from typing import TypedDict, List
from langchain_ollama import ChatOllama

class AgentState(TypedDict):
    input: str
    history: List[str]
    ai_response: str

# Use tinyllama (since it worked for you)
llm = ChatOllama(model="tinyllama")

def ai_node(state: AgentState) -> AgentState:
    # Limit memory window (important for small models)
    history_text = "\n".join(state["history"][-6:])

    full_prompt = f"""
You are a helpful AI assistant.
Answer clearly and stay consistent with the previous conversation.
Do not invent new past conversations.

Conversation history:
{history_text}

User: {state['input']}
Assistant:
"""

    response = llm.invoke(full_prompt)

    return {
        **state,
        "ai_response": response.content.strip()
    }

def update_memory(state: AgentState) -> AgentState:
    updated_history = state["history"] + [
        f"User: {state['input']}",
        f"Assistant: {state['ai_response']}"
    ]

    return {
        **state,
        "history": updated_history
    }

if __name__ == "__main__":
    state: AgentState = {
        "input": "",
        "history": [],
        "ai_response": ""
    }

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        state["input"] = user_input

        state = ai_node(state)
        print("\nAssistant:", state["ai_response"])

        state = update_memory(state)