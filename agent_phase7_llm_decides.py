from typing import TypedDict, List, Dict
from langchain_ollama import ChatOllama
import re

class AgentState(TypedDict):
    messages: List[Dict[str, str]]

llm = ChatOllama(model="tinyllama")

# -----------------------
# TOOL: Calculator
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
# TOOL PARSER
# -----------------------

def parse_llm_output(output: str):
    """
    Expecting one of:

    TOOL: calculator
    INPUT: 25 * 5

    OR

    RESPONSE: normal answer
    """

    if "TOOL:" in output and "INPUT:" in output:
        tool_match = re.search(r"TOOL:\s*(\w+)", output)
        input_match = re.search(r"INPUT:\s*(.+)", output)

        if tool_match and input_match:
            return {
                "type": "tool",
                "tool_name": tool_match.group(1).strip(),
                "tool_input": input_match.group(1).strip()
            }

    if "RESPONSE:" in output:
        response_match = re.search(r"RESPONSE:\s*(.+)", output, re.DOTALL)
        if response_match:
            return {
                "type": "response",
                "content": response_match.group(1).strip()
            }

    return {"type": "invalid", "content": output}


# -----------------------
# MAIN LOOP
# -----------------------

if __name__ == "__main__":
    state: AgentState = {
        "messages": [
            {
                "role": "system",
                "content": """
You are an intelligent agent.

When the user asks a math question, respond ONLY in this format:

TOOL: calculator
INPUT: <expression>

For all other questions, respond ONLY in this format:

RESPONSE: <your normal answer>

Do not say anything else.
"""
            }
        ]
    }

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        state["messages"].append({"role": "user", "content": user_input})

        response = llm.invoke(state["messages"])
        parsed = parse_llm_output(response.content)

        if parsed["type"] == "tool":
            if parsed["tool_name"] == "calculator":
                tool_result = calculator_tool(parsed["tool_input"])
                print("\nAssistant:", tool_result)

                # Add result to memory
                state["messages"].append({
                    "role": "assistant",
                    "content": tool_result
                })

        elif parsed["type"] == "response":
            print("\nAssistant:", parsed["content"])

            state["messages"].append({
                "role": "assistant",
                "content": parsed["content"]
            })

        else:
            print("\nAssistant (raw):", parsed["content"])
            state["messages"].append({
                "role": "assistant",
                "content": parsed["content"]
            })