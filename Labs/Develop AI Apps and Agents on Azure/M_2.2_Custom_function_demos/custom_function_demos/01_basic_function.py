# DEMO 01: Call a normal Python function. No AI, no Azure.


def calculate_cost(hours: float) -> float:
    """Calculate projector rental at INR 500 per hour."""
    hourly_rate = 500
    return hours * hourly_rate


# The programmer chooses the function and passes the argument.
hours = 3
result = calculate_cost(hours)
print("Function called: calculate_cost(3)")
print(f"Rental cost: INR {result}")

# Try changing hours to 5. Expected cost: INR 2500.
