from dotenv import load_dotenv
import os
import json
import re

# ---------------------------
# OPTIONAL OPENAI SETUP
# ---------------------------
try:
    from openai import OpenAI
    load_dotenv()
    client = OpenAI()
    API_AVAILABLE = True
except:
    API_AVAILABLE = False


MEMORY_FILE = "memory.json"


# ---------------------------
# MEMORY SYSTEM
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
# TOOL: CALCULATOR
# ---------------------------
def calculator_tool(expression):
    try:
        result = eval(expression)
        return str(result)
    except:
        return "Invalid mathematical expression."


# ---------------------------
# TOOL: MEMORY NAME RECALL
# ---------------------------
def recall_name(memory):
    for item in reversed(memory):
        if "my name is" in item["user"].lower():
            return item["user"].split("is")[-1].strip()
    return "I do not have that in memory."


# ---------------------------
# LOCAL FALLBACK BRAIN
# ---------------------------
def local_brain(user_input, memory):

    user_lower = user_input.lower()

    # Math detection
    if re.match(r"^[0-9\+\-\*/\.\(\) ]+$", user_input):
        return calculator_tool(user_input)

    # Name recall
    if "what is my name" in user_lower:
        return recall_name(memory)

    # Earlier conversation recall
    if "earlier" in user_lower or "talk about" in user_lower:
        if not memory:
            return "I do not have that in memory."
        return f"Previously you said: {memory[-1]['user']}"

    return "Running in hybrid local mode. Limited reasoning available."


# ---------------------------
# OPENAI BRAIN (OPTIONAL)
# ---------------------------
def openai_brain(user_input, memory):

    memory_text = ""
    for item in memory:
        memory_text += f"User: {item['user']}\nAssistant: {item['assistant']}\n"

    system_prompt = f"""
You are a memory-aware assistant.

Stored memory:
{memory_text}

If the answer is not in memory, say:
I do not have that in memory.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
    )

    return response.choices[0].message.content.strip()


# ---------------------------
# MAIN LOOP
# ---------------------------
def main():

    print("🚀 Hybrid Intelligent Agent Started")
    print("Type 'exit' to stop.\n")

    memory = load_memory()

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Shutting down agent.")
            break

        # Decide Brain
        if API_AVAILABLE:
            try:
                reply = openai_brain(user_input, memory)
            except:
                print("⚠ API unavailable. Switching to local mode.")
                reply = local_brain(user_input, memory)
        else:
            reply = local_brain(user_input, memory)

        print(f"\nAssistant: {reply}\n")

        # Save memory
        memory.append({
            "user": user_input,
            "assistant": reply
        })

        save_memory(memory)


if __name__ == "__main__":
    main()