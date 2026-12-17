"""Shared business functions. All values are fictional training data."""
import json
from pathlib import Path
from uuid import uuid4

INVENTORY = {"projector": 6, "camera": 3, "microphone": 12}
RATES = {"projector": 500, "camera": 800, "microphone": 200}


def get_inventory(item: str) -> str:
    """Return available units for an equipment item as JSON."""
    item = item.strip().lower()
    if item not in INVENTORY:
        return json.dumps({"error": "Unknown equipment", "item": item})
    return json.dumps({"item": item, "available_units": INVENTORY[item]})


def calculate_rental_cost(item: str, hours: float) -> str:
    """Calculate equipment rental cost in INR and return JSON."""
    item = item.strip().lower()
    if item not in RATES:
        return json.dumps({"error": "Unknown equipment", "item": item})
    if hours <= 0:
        return json.dumps({"error": "Hours must be greater than zero"})
    return json.dumps({"item": item, "hours": hours,
                       "hourly_rate_inr": RATES[item],
                       "total_cost_inr": RATES[item] * hours})


def generate_rental_report(item: str, hours: float, customer: str) -> str:
    """Create a local text estimate, not a booking or payment."""
    inventory = json.loads(get_inventory(item))
    cost = json.loads(calculate_rental_cost(item, hours))
    if "error" in inventory or "error" in cost:
        return json.dumps({"error": inventory.get("error", cost.get("error"))})
    folder = Path(__file__).resolve().parent / "reports"
    folder.mkdir(exist_ok=True)
    path = folder / f"rental_{uuid4().hex[:12]}.txt"
    path.write_text(
        f"EQUIPMENT RENTAL ESTIMATE\nCustomer: {customer}\n"
        f"Equipment: {cost['item']}\nAvailable units: {inventory['available_units']}\n"
        f"Hours: {hours}\nHourly rate: INR {cost['hourly_rate_inr']}\n"
        f"Total: INR {cost['total_cost_inr']}\nEstimate only; no booking made.\n",
        encoding="utf-8",
    )
    return json.dumps({"status": "Report generated", "file": str(path),
                       "total_cost_inr": cost["total_cost_inr"]})
