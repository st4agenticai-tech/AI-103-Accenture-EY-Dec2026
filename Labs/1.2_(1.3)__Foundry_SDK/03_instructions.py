"""Demo 3: Control the assistant with instructions. Run after configuring .env and az login."""

import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# load_dotenv()
# endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
# model = os.environ["FOUNDRY_MODEL_NAME"]

endpoint = "https://project68287655-resource.services.ai.azure.com/api/projects/Project68287655"
model = "gpt-5.2"

with DefaultAzureCredential() as credential, AIProjectClient(
    endpoint=endpoint, credential=credential
) as project_client:
    with project_client.get_openai_client() as openai_client:
        response = openai_client.responses.create(
            model=model,
            instructions="You are a friendly AI trainer. Use simple English, one analogy and one example.",
            input="Explain what an AI agent is.",
            store=False,
        )
        print(response.output_text)
