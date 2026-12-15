"""Demo 4: Maintain conversation context. Run after configuring .env and az login."""

import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

endpoint = "https://project68287655-resource.services.ai.azure.com/api/projects/Project68287655"
model = "gpt-5.2"

with DefaultAzureCredential() as credential, AIProjectClient(
    endpoint=endpoint, credential=credential
) as project_client:
    with project_client.get_openai_client() as openai_client:
        # Stored responses enable server-side chaining. Use only fictional data.
        first = openai_client.responses.create(
            model=model,
            input="My fictional company is Contoso. Annual leave is 20 days. Acknowledge this.",
            store=True,
        )
        print("Turn 1:", first.output_text)
        second = openai_client.responses.create(
            model=model,
            previous_response_id=first.id,
            input="How many annual leave days does my company provide?",
            store=True,
        )
        print("Turn 2:", second.output_text)
        # Optional cleanup of stored responses created by this demo.
        for response_id in (second.id, first.id):
            try:
                openai_client.responses.delete(response_id)
            except Exception as exc:
                print("Cleanup warning:", exc)
