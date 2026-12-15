import os
from openai import OpenAI

base_url = "https://project68350331-resource.openai.azure.com/openai/v1"
deployment = "gpt-5.2"
api_key="AKeDqxkUG5dVdvBVhNjRVolKvSEydKCbb49NKKiYTKYj23Ya5GDhJQQJ99CLACqBBLyXJ3w3AAAAACOGtRja"

# Initialize OpenAI client
client = OpenAI(
    base_url=base_url,
    api_key="AKeDqxkUG5dVdvBVhNjRVolKvSEydKCbb49NKKiYTKYj23Ya5GDhJQQJ99CLACqBBLyXJ3w3AAAAACOGtRja"
)

# Send a request to the model
completion = client.chat.completions.create(
    model=deployment, # gpt-5.2
    messages=[
        {
            "role": "user",
            "content": "Explain MS Azure AI Search."
        }
    ]
)

print(completion)

print("**" * 50)
print("**" * 50)
# Display the response
print(completion.choices[0].message.content)