from typing import TypedDict
from langchain_ollama import ChatOllama

class AgentState(TypedDict):
    input: str
    ai_response: str
    final_output: str

llm = ChatOllama(model="tinyllama")

def ai_node(state: AgentState) -> AgentState:
    response = llm.invoke(state["input"])
    return {**state, "ai_response": response.content}

def summarize_node(state: AgentState) -> AgentState:
    prompt = f"Summarize this in 1 line:\n{state['input']}"
    response = llm.invoke(prompt)
    return {**state, "ai_response": response.content}

def format_node(state: AgentState) -> AgentState:
    formatted = f"\n🧠 FINAL OUTPUT:\n\n{state['ai_response']}"
    return {**state, "final_output": formatted}

# Router
def router(state: AgentState) -> AgentState:
    if len(state["input"]) > 100:
        return summarize_node(state)
    else:
        return ai_node(state)

if __name__ == "__main__":
    user_input = input("Enter something:\n")

    state = {
        "input": user_input,
        "ai_response": "",
        "final_output": ""
    }

    state = router(state)
    state = format_node(state)

    print(state["final_output"])