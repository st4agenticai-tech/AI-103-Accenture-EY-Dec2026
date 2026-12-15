import os
from pathlib import Path
from openai import OpenAI

endpoint = 'https://ai-agents-project68359416-resource.openai.azure.com/'
model_deployment = 'gpt-5'
api_key = 'DNyewYWjhcWBn2C0qFdNIQ77U5pc8ixAKI3gCliKRMoSvImssuTKJQQJ99CLACfhMk5XJ3w3AAAAACOGPOa7'

# Connect directly to the Azure OpenAI v1 endpoint.
client = OpenAI(
    api_key= api_key,
    base_url=endpoint.rstrip("/") + "/openai/v1/",
)

# Demo 1: Run Python for a simple calculation.
response = client.responses.create(
    model=model_deployment,
    instructions="You are a helpful AI assistant. Use Python to calculate the answer.",
    input="What is the square root of 16? Print the result using Python.",
    tools=[{"type": "code_interpreter", "container": {"type": "auto"}}],
    tool_choice="required",
    store=False
)

print(response.output_text)
print("\nTool used:", any(item.type == "code_interpreter_call" for item in response.output))
