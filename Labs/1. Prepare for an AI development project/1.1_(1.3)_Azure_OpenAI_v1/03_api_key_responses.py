"""Demo 03: First Responses API call using an API key."""

from openai import OpenAI

base_url = "https://project68350331-resource.openai.azure.com/openai/v1"
deployment = "gpt-5.2"
api_key="AKeDqxkUG5dVdvBVhNjRVolKvSEydKCbb49NKKiYTKYj23Ya5GDhJQQJ99CLACqBBLyXJ3w3AAAAACOGtRja"

# Initialize OpenAI client
client = OpenAI(
    base_url=base_url,
    api_key=api_key
)

# Send request using Responses API
response = client.responses.create(
    model=deployment,
    input="Explain the difference between AI and Agentic AI in two sentences.",

)

# Display response

print(response)

print("**"* 50)

print(response.output_text)
