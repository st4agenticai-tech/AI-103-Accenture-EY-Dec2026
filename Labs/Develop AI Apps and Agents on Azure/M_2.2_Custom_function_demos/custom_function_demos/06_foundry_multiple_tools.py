# DEMO 06: Multiple tools, conversation history and report generation.
import os
import json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, FunctionTool
from openai.types.responses.response_input_param import FunctionCallOutput
from demo_functions import get_inventory, calculate_rental_cost, generate_rental_report

load_dotenv()
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")
if not project_endpoint or not model_deployment:
    raise ValueError("Set PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME in .env")

# JSON schema describes the inputs expected by each Python function.
item_property = {"type": "string", "description": "projector, camera, or microphone"}
hours_property = {"type": "number", "description": "Positive rental duration in hours"}

inventory_tool = FunctionTool(
    name="get_inventory",
    description="Get the number of available units of an equipment item.",
    parameters={"type": "object", "properties": {"item": item_property},
                "required": ["item"], "additionalProperties": False},
    strict=True,
)
cost_tool = FunctionTool(
    name="calculate_rental_cost",
    description="Calculate equipment rental cost in INR.",
    parameters={"type": "object", "properties": {"item": item_property, "hours": hours_property},
                "required": ["item", "hours"], "additionalProperties": False},
    strict=True,
)
report_tool = FunctionTool(
    name="generate_rental_report",
    description="Generate a local rental estimate text file when the user asks for a report.",
    parameters={"type": "object", "properties": {
        "item": item_property, "hours": hours_property,
        "customer": {"type": "string", "description": "Customer name"}},
        "required": ["item", "hours", "customer"], "additionalProperties": False},
    strict=True,
)

# Map the agent's requested tool name to the actual local function.
functions = {"get_inventory": get_inventory,
             "calculate_rental_cost": calculate_rental_cost,
             "generate_rental_report": generate_rental_report}

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    agent = project_client.agents.create_version(
        agent_name="demo-equipment-multiple",
        definition=PromptAgentDefinition(
            model=model_deployment,
            instructions=("You are an equipment rental assistant. Use tools for stock and costs. "
                          "Generate a local report only when explicitly requested. "
                          "Reports are estimates, not reservations. Ask for missing details."),
            tools=[inventory_tool, cost_tool, report_tool],
        ),
    )
    try:
        # Reuse one conversation so follow-up prompts retain context.
        conversation = openai_client.conversations.create()
        reference = {"agent_reference": {"name": agent.name, "type": "agent_reference"}}
        print("Try: How many cameras are available and what is the cost for 3 hours?")
        print("Then: Generate a report for Contoso Training. Type quit to exit.")
        while True:
            user_input = input("\nUSER: ").strip()
            if user_input.lower() == "quit":
                break
            if not user_input:
                continue
            openai_client.conversations.items.create(
                conversation_id=conversation.id,
                items=[{"type": "message", "role": "user", "content": user_input}],
            )
            response = openai_client.responses.create(
                conversation=conversation.id, extra_body=reference, input=[],
            )
            for _ in range(8):
                if response.status == "failed":
                    print("Response failed:", response.error)
                    break
                # Start a new output list for every response.
                input_list = []
                for item in response.output:
                    if item.type != "function_call":
                        continue
                    print("TOOL REQUEST:", item.name, item.arguments)
                    function = functions.get(item.name)
                    if function is None:
                        result = json.dumps({"error": "Unknown function"})
                    else:
                        try:
                            result = function(**json.loads(item.arguments))
                        except (TypeError, ValueError, OSError) as error:
                            result = json.dumps({"error": str(error)})
                    print("TOOL RESULT:", result)
                    input_list.append(FunctionCallOutput(
                        type="function_call_output", call_id=item.call_id, output=result,
                    ))
                if not input_list:
                    print("AGENT:", response.output_text)
                    break
                response = openai_client.responses.create(
                    conversation=conversation.id, extra_body=reference, input=input_list,
                )
            else:
                print("Stopped after 8 tool-call rounds.")
                break
    finally:
        project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
        print("Demo agent version deleted.")
