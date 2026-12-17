# DEMO 04: A custom function can perform an action, not just return data.
import json
from pathlib import Path
from demo_functions import generate_rental_report

# Call a function that uses two other functions and writes a local file.
arguments = {"item": "camera", "hours": 3, "customer": "Contoso Training"}
print("Arguments:", arguments)
result = generate_rental_report(**arguments)
print("Function output:", result)

# Open the generated report and display its contents.
report = json.loads(result)
if report.get("status") == "Report generated":
    print("\nGenerated file contents:")
    print(Path(report["file"]).read_text(encoding="utf-8"))

# This is a local estimate only. No payment or reservation occurs.
