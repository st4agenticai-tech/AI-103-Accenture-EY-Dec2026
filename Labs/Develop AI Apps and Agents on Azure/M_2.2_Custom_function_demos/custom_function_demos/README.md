# Custom function calling — pre-lab demos

Six progressive demos for an equipment rental assistant. The data and rates are fictional. These are original training examples, not replacements for the official astronomy lab.

## 1. Start offline (no Azure or packages needed)
Open this folder in VS Code. In PowerShell, run each file separately:

```powershell
python 01_basic_function.py
python 02_arguments_and_json.py
python 03_simulated_function_call.py
python 04_generate_report.py
```

| Demo | Trainer explanation | Expected result |
|---|---|---|
| 01 | The developer chooses a function and supplies an argument. Change the hours to 5. | INR 1500 (or 2500 for 5 hours) |
| 02 | JSON is text; json.loads converts it to a dictionary; **kwargs passes named arguments. | Camera, 3 hours, INR 2400 |
| 03 | The mock agent requests two tools; Python executes them; call_id matches each result to its request. No AI runs here. | 3 cameras, INR 2400 |
| 04 | A function can combine business logic and create a local artifact. | Text estimate under reports/ |

`demo_functions.py` is the shared business logic. Open it to show inventory, rates, validation and report creation.

## 2. Connect to Microsoft Foundry (demos 05–06 only)

Use Python 3.13 as specified by the current official lab (Python 3.14 is not supported by all its dependencies). If you already have the official lab environment with compatible packages, you can use it instead of creating another one.

```powershell
py -3.13 -m venv labenv
.\labenv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`: use the project-level endpoint ending in `/api/projects/<project-name>` and the exact name of an existing, compatible model deployment in the same Foundry resource. Do not use the agent's Responses API endpoint. Confirm the model works in the playground.

```powershell
az login
python 05_foundry_single_tool.py
python 06_foundry_multiple_tools.py
```

Authentication requires Azure CLI or another supported DefaultAzureCredential source, an authorized account and a usable Foundry deployment. If Azure CLI login fails with an access-pass error, contact the lab administrator. The model calls may incur Azure charges. Both scripts attempt to delete only their own demo agent version in `finally`; they do not delete the shared project or model deployment.

### Demo 05: one tool
Show the FunctionTool definition (name, description, parameters, required, strict), the agent definition, and the console TOOL REQUEST / TOOL RESULT logs. The model chooses the function and arguments; Python executes it. Expected answer: three cameras are available.

### Demo 06: multiple tools and follow-up
Try these prompts in order:

1. How many cameras are available and what is the cost for 3 hours?
2. Generate a report for Contoso Training.
3. What is the rental cost for a projector for 5 hours?
4. How many laptops are available?
5. quit

Expected business results: three cameras, INR 2400; local report file; INR 2500; unknown equipment or clarification. Exact model wording and tool-call order can vary. No real booking or payment occurs. Each tool call round has a safety limit of eight iterations.

## 3. Transition to the official lab

| Equipment demo | Official astronomy concept |
|---|---|
| get_inventory(item) | next_visible_event(location): retrieve information |
| calculate_rental_cost(item, hours) | calculate_observation_cost(telescope_tier, hours, priority): business calculation |
| generate_rental_report(item, hours, customer) | generate_observation_report(...): generate a file |
| FunctionTool JSON schema | Describe tools and inputs to the agent |
| json.loads + **kwargs | Convert and unpack model-supplied arguments |
| FunctionCallOutput + call_id | Return a result tied to the model's tool request |
| Same conversation ID | Preserve follow-up context |

Official lab: https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/02-agent-custom-tools.html

Validation: all Python files are syntax-checked; offline demos are run locally. Live Foundry execution requires your Azure environment and is not tested here.
