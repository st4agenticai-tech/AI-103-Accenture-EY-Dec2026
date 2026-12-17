# DEMO 05: Real Microsoft Foundry agent with one custom function.
import os
import json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, FunctionTool
from openai.types.responses.response_input_param import FunctionCallOutput
from demo_functions import get_inventory

load_dotenv()
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")
if not project_endpoint or not model_deployment:
    raise ValueError("Set PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME in .env")

# Describe the tool to the model; the implementation stays in Python.
inventory_tool = FunctionTool(
    name="get_inventory",
    description="Get available units of an equipment item: projector, camera, or microphone.",
    parameters={
        "type": "object",
        "properties": {"item": {"type": "string", "description": "Equipment name"}},
        "required": ["item"],
        "additionalProperties": False,
    },
    strict=True,
)

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    # Create a temporary agent version with one function tool.
    agent = project_client.agents.create_version(
        agent_name="demo-equipment-single",
        definition=PromptAgentDefinition(
            model=model_deployment,
            instructions="You are an equipment assistant. Always use get_inventory for stock questions.",
            tools=[inventory_tool],
        ),
    )
    try:
        conversation = openai_client.conversations.create()
        reference = {"agent_reference": {"name": agent.name, "type": "agent_reference"}}
        prompt = "How many cameras are available?"
        print("USER:", prompt)
        openai_client.conversations.items.create(
            conversation_id=conversation.id,
            items=[{"type": "message", "role": "user", "content": prompt}],
        )
        response = openai_client.responses.create(
            conversation=conversation.id, extra_body=reference, input=[],
        )

        # The agent requests a function; our application executes it.
        for _ in range(8):
            if response.status == "failed":
                raise RuntimeError(f"Response failed: {response.error}")
            input_list = []
            for item in response.output:
                if item.type == "function_call":
                    print("TOOL REQUEST:", item.name, item.arguments)
                    if item.name != "get_inventory":
                        result = json.dumps({"error": "Unknown function"})
                    else:
                        result = get_inventory(**json.loads(item.arguments))
                    print("TOOL RESULT:", result)
                    input_list.append(FunctionCallOutput(
                        type="function_call_output", call_id=item.call_id, output=result,
                    ))
            if not input_list:
                print("AGENT:", response.output_text)
                break
            # Send results to the same conversation, correlated by call_id.
            response = openai_client.responses.create(
                conversation=conversation.id, extra_body=reference, input=input_list,
            )
        else:
            print("Stopped after 8 tool-call rounds.")
    finally:
        project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
        print("Demo agent version deleted.")
