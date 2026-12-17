# DEMO 03: Simulate the tool requests that an AI model could return.
# No real model is used. The two requests below are fixed examples.
import json
from demo_functions import get_inventory, calculate_rental_cost

print("USER: Is a camera available and what does 3 hours cost?")

# Mock response.output from an agent.
response_output = [
    {"type": "function_call", "name": "get_inventory",
            "arguments": '{"item": "camera"}', "call_id": "call_001"},
    {"type": "function_call", "name": "calculate_rental_cost",
            "arguments": '{"item": "camera", "hours": 3}', "call_id": "call_002"},
]

# Only functions in this dictionary can be executed.
functions = {
    "get_inventory": get_inventory,
    "calculate_rental_cost": calculate_rental_cost,
}

# Process the requested calls and match each result to its call ID.
input_list = []
for item in response_output:
    if item["type"] == "function_call":
        name = item["name"]
        arguments = json.loads(item["arguments"])
        print(f"TOOL REQUEST: {name}({arguments})")

        result = functions[name](**arguments)
        input_list.append({
            "type": "function_call_output",
            "call_id": item["call_id"],
            "output": result,
        })

print("\nTool outputs to return to an agent:")
print(json.dumps(input_list, indent=2))

# Simulate the final answer using the returned results.
stock = json.loads(input_list[0]["output"])
cost = json.loads(input_list[1]["output"])
print(f"\nSIMULATED AGENT: {stock['available_units']} cameras are available. "
      f"Three hours costs INR {cost['total_cost_inr']}.")