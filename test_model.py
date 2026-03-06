

from langchain_ollama import ChatOllama

llm = ChatOllama(model="tinyllama")

response = llm.invoke("Explain AI in 2 lines.")

print("\nModel Response:\n")
print(response.content)