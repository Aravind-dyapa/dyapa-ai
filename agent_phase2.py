from typing import TypedDict
from langchain_ollama import ChatOllama

# 1️⃣ Define State
class AgentState(TypedDict):
    input: str
    ai_response: str
    final_output: str

# 2️⃣ Load Model
llm = ChatOllama(model="tinyllama")

# 3️⃣ Node 1 - AI Generator
def ai_node(state: AgentState) -> AgentState:
    response = llm.invoke(state["input"])
    return {
        **state,
        "ai_response": response.content
    }

# 4️⃣ Node 2 - Formatter
def format_node(state: AgentState) -> AgentState:
    formatted = f"🔥 AI SAYS:\n\n{state['ai_response']}"
    return {
        **state,
        "final_output": formatted
    }

# 5️⃣ Run Pipeline
if __name__ == "__main__":
    state = {
        "input": "Explain Machine Learning in 2 lines.",
        "ai_response": "",
        "final_output": ""
    }

    state = ai_node(state)
    state = format_node(state)

    print("\nFinal Output:\n")
    print(state["final_output"])