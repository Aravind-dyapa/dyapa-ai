from typing import TypedDict
from langchain_ollama import ChatOllama

# 1️⃣ Define State
class AgentState(TypedDict):
    input: str
    output: str

# 2️⃣ Load Model
llm = ChatOllama(model="tinyllama")

# 3️⃣ Define Node
def ai_node(state: AgentState) -> AgentState:
    response = llm.invoke(state["input"])
    return {
        "input": state["input"],
        "output": response.content
    }

# 4️⃣ Run Node
if __name__ == "__main__":
    state = {
        "input": "Explain Artificial Intelligence in 2 lines.",
        "output": ""
    }

    new_state = ai_node(state)

    print("\nFinal Output:\n")
    print(new_state["output"])