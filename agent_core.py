from dotenv import load_dotenv
import os
import json
import ast
import operator
import wikipedia

load_dotenv()

# ---------------------------
# TRY OPENAI
# ---------------------------
try:
    from openai import OpenAI
    client = OpenAI()
    API_AVAILABLE = True
except:
    API_AVAILABLE = False

MEMORY_FILE = "memory.json"

# ---------------------------
# SAFE CALCULATOR
# ---------------------------
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

def safe_eval(expr):
    def eval_node(node):
        if isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            return operators[type(node.op)](
                eval_node(node.left),
                eval_node(node.right)
            )
        else:
            raise TypeError(node)

    node = ast.parse(expr, mode="eval").body
    return eval_node(node)


# ---------------------------
# MEMORY
# ---------------------------
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)


# ---------------------------
# WIKIPEDIA TOOL
# ---------------------------
def search_wikipedia(query):

    try:
        summary = wikipedia.summary(query, sentences=2)
        return summary
    except:
        return None


# ---------------------------
# LOCAL BRAIN
# ---------------------------
def local_brain(user_input, memory):

    text = user_input.lower()

    # Name recall
    if "what is my name" in text:
        for item in reversed(memory):
            if "my name is" in item["user"].lower():
                return item["user"].split("is")[-1].strip()
        return "I don't know your name yet."

    # Conversation recall
    if "what did we talk about" in text or "earlier" in text:
        if not memory:
            return "We haven't talked much yet."
        return f"Earlier you said: {memory[-1]['user']}"

    # PM of India
    if "prime minister of india" in text or "pm of india" in text:
        return "The Prime Minister of India is Narendra Modi."

    # Calculator
    try:
        if any(op in user_input for op in ["+", "-", "*", "/"]):
            result = safe_eval(user_input)
            return f"The answer is {result}"
    except:
        pass

    # Wikipedia knowledge
    wiki = search_wikipedia(user_input)
    if wiki:
        return wiki

    return "I couldn't find an answer yet, but I'm still learning."


# ---------------------------
# MEMORY FORMAT
# ---------------------------
def memory_to_text(memory):

    formatted = ""

    for item in memory[-10:]:
        formatted += f"User: {item['user']}\n"
        formatted += f"Assistant: {item['assistant']}\n"

    return formatted


# ---------------------------
# MAIN RESPONSE
# ---------------------------
def get_response(user_input):

    memory = load_memory()

    if API_AVAILABLE:

        try:

            memory_text = memory_to_text(memory)

            system_prompt = f"""
You are Dyapa, an intelligent AI assistant.

Conversation memory:
{memory_text}

Answer helpfully.
"""

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ]
            )

            assistant_reply = response.choices[0].message.content.strip()

        except:
            assistant_reply = local_brain(user_input, memory)

    else:
        assistant_reply = local_brain(user_input, memory)

    memory.append({
        "user": user_input,
        "assistant": assistant_reply
    })

    save_memory(memory)

    return assistant_reply


# ---------------------------
# REQUIRED BY app.py
# ---------------------------
def run_agent(user_input):
    return get_response(user_input)
