import os
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load configuration
load_dotenv()

# 2. Connect to Azure OpenAI
client = OpenAI(
    base_url=os.getenv("AZURE_OPENAI_ENDPOINT").rstrip("/") + "/openai/v1/",
    api_key=os.getenv("AZURE_OPENAI_API_KEY")
)
model = os.getenv("MODEL_DEPLOYMENT")

# 3. Create a custom Python function
def get_time():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")

# 4. Describe the function to the AI model
tools = [
    {
        "type": "function",
        "name": "get_time",
        "description": "Get the current time of the computer.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    }
]

# 5. Send a question to the model
response = client.responses.create(
    model=model,
    input="What is the current time?",
    tools=tools,
    tool_choice="required"
)

# 6. Execute the requested function
input_list = []

for item in response.output:
    if item.type == "function_call":
        if item.name == "get_time":

            result = get_time()

            print("Function executed:", item.name)
            print("Function result:", result)

            input_list.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": result
            })

# 7. Send the function result back to the model
final_response = client.responses.create(
    model=model,
    previous_response_id=response.id,
    input=input_list,
    tools=tools,
    tool_choice="none"
)

# 8. Display the final answer
print("Final answer:", final_response.output_text)