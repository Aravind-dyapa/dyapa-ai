from typing import TypedDict, List, Dict
from langchain_ollama import ChatOllama
import re

class AgentState(TypedDict):
    messages: List[Dict[str, str]]

llm = ChatOllama(model="tinyllama")

# -----------------------
# TOOL 1: Calculator
# -----------------------

def calculator_tool(expression: str) -> str:
    try:
        # Only allow safe math characters
        if not re.match(r"^[0-9+\-*/(). ]+$", expression):
            return "Invalid mathematical expression."

        result = eval(expression)
        return f"The result is {result}"
    except Exception:
        return "Error calculating expression."


# -----------------------
# ROUTER
# -----------------------

def route_input(user_input: str) -> str:
    """
    Decide whether to use calculator or LLM.
    """
    # Simple heuristic: if input contains math operators
    if re.search(r"[0-9]+\s*[\+\-\*/]\s*[0-9]+", user_input):
        return "calculator"
    return "llm"


# -----------------------
# AI NODE
# -----------------------

def llm_node(state: AgentState) -> AgentState:
    response = llm.invoke(state["messages"])

    updated_messages = state["messages"] + [
        {"role": "assistant", "content": response.content.strip()}
    ]

    return {"messages": updated_messages}


# -----------------------
# MAIN LOOP
# -----------------------

if __name__ == "__main__":
    state: AgentState = {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful AI assistant."
            }
        ]
    }

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        decision = route_input(user_input)

        if decision == "calculator":
            result = calculator_tool(user_input)

            state["messages"].append(
                {"role": "user", "content": user_input}
            )
            state["messages"].append(
                {"role": "assistant", "content": result}
            )

            print("\nAssistant:", result)

        else:
            state["messages"].append(
                {"role": "user", "content": user_input}
            )

            state = llm_node(state)

            print("\nAssistant:", state["messages"][-1]["content"])