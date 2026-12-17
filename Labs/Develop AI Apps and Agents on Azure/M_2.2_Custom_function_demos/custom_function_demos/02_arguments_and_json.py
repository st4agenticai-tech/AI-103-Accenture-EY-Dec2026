# DEMO 02: Named arguments, JSON, and **kwargs.
import json
from demo_functions import calculate_rental_cost

# Imagine an application received these arguments as JSON text.
arguments = '{"item": "camera", "hours": 3}'
print("\n","JSON text:", arguments)

# Convert JSON text to a Python dictionary.
kwargs = json.loads(arguments)
print("\n", "Python dictionary:", kwargs)

# **kwargs unpacks the dictionary as named function arguments.
# Equivalent to calculate_rental_cost(item="camera", hours=3).
result = calculate_rental_cost(**kwargs)
print("\n","Function result (JSON):", result, "\n")

# Read one value from the returned JSON.
result_dict = json.loads(result)
print("Rental cost: INR", result_dict["total_cost_inr"])

# Try item="projector" and hours=5. Also try hours=-1 in the JSON
# and inspect the returned error (the final print expects a valid result).
