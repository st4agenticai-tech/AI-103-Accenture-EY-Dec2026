"""Demo 05: Compare Chat Completions and Responses API."""
from openai import OpenAI

base_url = "https://project68333163-resource.openai.azure.com/openai/v1"
deployment = "gpt-5.2"
api_key="Bf6joGFzUWUAcnFyqSdrf1dveW9rUjYVzM0OawHOyrIzIds9UTZMJQQJ99CLACqBBLyXJ3w3AAAAACOGbHz1"


# Initialize OpenAI client
client = OpenAI(
    base_url=base_url,
    api_key=api_key
)

# Common prompt and instructions
question = "Explain Azure AI Search using a library analogy in three sentences."

instructions = "You are a friendly corporate AI trainer. Use simple English."

# Method 1: Chat Completions API
chat = client.chat.completions.create(
    model=deployment,
    messages=[
        {"role": "system", "content": instructions},
        {"role": "user", "content": question}
    ]
)

# Method 2: Responses API
response = client.responses.create(
    model=deployment,
    instructions=instructions,
    input=question,
)

# Display Chat Completions output
print("\n===== CHAT COMPLETIONS API =====\n")
print(chat.choices[0].message.content)

# Display Responses API output
print("\n===== RESPONSES API =====\n")
print(response.output_text)