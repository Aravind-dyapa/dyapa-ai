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
        if not re.match(r"^[0-9+\-*/(). ]+$", expression):
            return "Invalid mathematical expression."
        result = eval(expression)
        return f"The result is {result}"
    except Exception:
        return "Error calculating expression."


# -----------------------
# TOOL 2: Word Counter
# -----------------------

def word_count_tool(text: str) -> str:
    words = text.split()
    return f"The sentence contains {len(words)} words."


# -----------------------
# HYBRID ROUTER
# -----------------------

def route_input(user_input: str) -> str:
    # Detect pure math expression
    if re.fullmatch(r"[0-9+\-*/(). ]+", user_input.strip()):
        return "calculator"

    # Detect word count request
    if "count words" in user_input.lower():
        return "word_counter"

    return "llm"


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
            print("\nAssistant:", result)

            state["messages"].append({"role": "user", "content": user_input})
            state["messages"].append({"role": "assistant", "content": result})

        elif decision == "word_counter":
            result = word_count_tool(user_input)
            print("\nAssistant:", result)

            state["messages"].append({"role": "user", "content": user_input})
            state["messages"].append({"role": "assistant", "content": result})

        else:
            state["messages"].append({"role": "user", "content": user_input})
            response = llm.invoke(state["messages"])

            print("\nAssistant:", response.content.strip())

            state["messages"].append({
                "role": "assistant",
                "content": response.content.strip()
            })