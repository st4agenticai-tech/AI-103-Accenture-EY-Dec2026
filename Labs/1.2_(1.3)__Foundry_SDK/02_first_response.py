"""Demo 2: First Responses API request. Run after configuring .env and az login."""

import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# load_dotenv()
# endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
# model = os.environ["FOUNDRY_MODEL_NAME"]


endpoint = "https://project68350331-resource.services.ai.azure.com/api/projects/Project68350331"
model = "gpt-5.2"

with DefaultAzureCredential() as credential, AIProjectClient(
    endpoint=endpoint, credential=credential) as project_client:
    with project_client.get_openai_client() as openai_client:

        response = openai_client.responses.create(
            model=model,
            input="Explain cloud computing in three simple sentences."
        )
        print(response.output_text)

# OpenAI SDK
# openai_client = OpenAI(Endpoint=endpoint, credential=credential)
# openai_client.method


# FOUNDRY SDK

# project_client = AIProjectClient(endpoint, credential)
# openai_client = project_client.get_openai_client()
# openai_client.method