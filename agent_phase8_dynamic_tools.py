from typing import TypedDict, List, Dict, Callable
from langchain_ollama import ChatOllama
import re

class AgentState(TypedDict):
    messages: List[Dict[str, str]]

llm = ChatOllama(model="tinyllama")

# -----------------------
# TOOL IMPLEMENTATIONS
# -----------------------

def calculator_tool(input_text: str) -> str:
    try:
        if not re.fullmatch(r"[0-9+\-*/(). ]+", input_text.strip()):
            return "Invalid mathematical expression."
        result = eval(input_text)
        return f"The result is {result}"
    except Exception:
        return "Error calculating expression."

def word_count_tool(input_text: str) -> str:
    words = input_text.split()
    return f"The sentence contains {len(words)} words."

def reverse_text_tool(input_text: str) -> str:
    return f"Reversed text: {input_text[::-1]}"

# -----------------------
# TOOL REGISTRY
# -----------------------

tools: Dict[str, Callable[[str], str]] = {
    "calculator": calculator_tool,
    "word_counter": word_count_tool,
    "reverse_text": reverse_text_tool,
}

# -----------------------
# ROUTER
# -----------------------

def route_input(user_input: str) -> str:
    if re.fullmatch(r"[0-9+\-*/(). ]+", user_input.strip()):
        return "calculator"

    if "count words" in user_input.lower():
        return "word_counter"

    if user_input.lower().startswith("reverse"):
        return "reverse_text"

    return "llm"

# -----------------------
# MAIN LOOP
# -----------------------

if __name__ == "__main__":
    state: AgentState = {
        "messages": [
            {"role": "system", "content": "You are a helpful AI assistant."}
        ]
    }

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        decision = route_input(user_input)

        if decision in tools:
            result = tools[decision](user_input)
            print("\nAssistant:", result)

            state["messages"].append({"role": "user", "content": user_input})
            state["messages"].append({"role": "assistant", "content": result})

        else:
            state["messages"].append({"role": "user", "content": user_input})
            response = llm.invoke(state["messages"])

            output = response.content.strip()
            print("\nAssistant:", output)

            state["messages"].append({
                "role": "assistant",
                "content": output
            })