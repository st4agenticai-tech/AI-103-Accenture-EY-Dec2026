"""Demo 04: Keyless Responses API using Microsoft Entra ID."""

from openai import OpenAI
from azure.identity import InteractiveBrowserCredential
from azure.identity import get_bearer_token_provider

base_url = "https://project68333163-resource.openai.azure.com/openai/v1"
deployment = "gpt-5.2"
api_key="Bf6joGFzUWUAcnFyqSdrf1dveW9rUjYVzM0OawHOyrIzIds9UTZMJQQJ99CLACqBBLyXJ3w3AAAAACOGbHz1"

# Authenticate through browser
credential = InteractiveBrowserCredential()

# Get access token automatically
token_provider = get_bearer_token_provider(
    credential,
    "https://ai.azure.com/.default"
)

# Initialize OpenAI client
client = OpenAI(
    base_url=base_url,
    api_key=token_provider
)

print("Authenticating and sending request...")

# Send request using Responses API
response = client.responses.create(
    model=deployment,
    input="Explain why keyless authentication is useful for enterprise AI apps.",
    store=False
)

# Display response
print(response.output_text)