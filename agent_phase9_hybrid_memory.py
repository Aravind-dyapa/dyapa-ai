from dotenv import load_dotenv
import os
import json

# Try importing OpenAI safely
try:
    from openai import OpenAI
    load_dotenv()
    client = OpenAI()
    API_AVAILABLE = True
except:
    API_AVAILABLE = False

MEMORY_FILE = "memory.json"


# ---------------------------
# LOAD MEMORY
# ---------------------------
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []


# ---------------------------
# SAVE MEMORY
# ---------------------------
def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)


# ---------------------------
# SIMPLE LOCAL BRAIN
# ---------------------------
def local_brain(user_input, memory):
    user_input_lower = user_input.lower()

    # Name recall logic
    if "what is my name" in user_input_lower:
        for item in reversed(memory):
            if "my name is" in item["user"].lower():
                return item["user"].split("is")[-1].strip()
        return "I do not have that in memory."

    # If asking about earlier conversation
    if "earlier" in user_input_lower or "talk about" in user_input_lower:
        if not memory:
            return "I do not have that in memory."
        return f"We previously discussed: {memory[-1]['user']}"

    return "I'm running in local fallback mode. Limited reasoning available."


# ---------------------------
# BUILD MEMORY TEXT
# ---------------------------
def memory_to_text(memory):
    formatted = ""
    for item in memory:
        formatted += f"User: {item['user']}\n"
        formatted += f"Assistant: {item['assistant']}\n"
    return formatted


# ---------------------------
# MAIN LOOP
# ---------------------------
def main():
    print("Hybrid persistent agent started. Type 'exit' to stop.\n")

    memory = load_memory()

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Exiting agent.")
            break

        assistant_reply = None

        # Try OpenAI first
        if API_AVAILABLE:
            try:
                memory_text = memory_to_text(memory)

                system_prompt = f"""
You are a strict memory-aware assistant.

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

                assistant_reply = response.choices[0].message.content.strip()

            except Exception as e:
                print("⚠ API unavailable. Switching to local brain.")
                assistant_reply = local_brain(user_input, memory)

        else:
            assistant_reply = local_brain(user_input, memory)

        print(f"\nAssistant: {assistant_reply}\n")

        # Save memory
        memory.append({
            "user": user_input,
            "assistant": assistant_reply
        })

        save_memory(memory)


if __name__ == "__main__":
    main()