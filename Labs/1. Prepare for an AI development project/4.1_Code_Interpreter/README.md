# Code Interpreter – Azure OpenAI v1 Python practicals

Four independent demos from basic to moderate, based on the Responses API slide. Use a compatible deployed model (for example GPT-4.1 where available). No local pandas or matplotlib installation is needed: the remote tool executes its generated Python code.

## Setup from scratch (Windows / VS Code)
1. Deploy a compatible model in Microsoft Foundry. Copy its deployment name, Azure OpenAI resource endpoint and API key. Use the resource endpoint WITHOUT `/openai/v1/`; scripts append that path.
2. Open the extracted folder in VS Code. Run `python -m venv .venv`, then `.\.venv\Scripts\Activate.ps1` in PowerShell.
3. Run `python -m pip install -r requirements.txt`.
4. Run `Copy-Item .env.example .env` and edit the three values. Never share the key. This lab uses API-key authentication for simplicity; Entra ID is preferable for production.
5. Run each script using the commands below. Every script has its own connection setup.

## Demo 1 – Basic mathematics (5 min)
`python 01_basic_math.py`
Expected: square root of 16 is 4; Tool used: True. Change the prompt to calculate the square root of 144.

## Demo 2 – Student marks (10 min)
`python 02_student_marks.py`
Expected: total 430, average 86, highest 95 (Neha), lowest 78 (Aman). Inspect the returned Python code and logs. Change one mark and compare the result. `include` requests tool execution output; this is useful for teaching what the model actually ran.

## Demo 3 – CSV analysis (10 min)
`python 03_analyse_sales_csv.py`
The script uploads a fictional sales dataset and attaches its file ID to the automatic container. Expected total revenue INR 1,125,000; Laptop 750,000; Monitor 300,000; Keyboard 75,000; total units 120; no missing values. Change a CSV value and run again. The uploaded input is deleted in finally.

## Demo 4 – Chart generation and download (15 min)
`python 04_generate_download_chart.py`
Expected: PNG bar chart in the `output/` folder, with Laptop highest. Open the file in VS Code. The script extracts container file citations and downloads the PNG before deleting the uploaded input. If no PNG citation is returned, inspect the response. Generated content can vary by run.

## Key concepts
- `tools`: makes Code Interpreter available.
- `container: {"type": "auto"}`: lets the service manage a sandbox.
- `tool_choice="required"`: requires a tool call; only Code Interpreter is supplied.
- `file_ids`: makes uploaded inputs available to the sandbox.
- `response.output_text`: natural-language answer.
- `response.output`: structured tool call information and messages.
- `container_file_citation`: reference used to retrieve generated files.
- `store=False`: opts out of response storage; does not itself delete uploaded files or containers.

## Troubleshooting and safety
- 401: check key and resource endpoint; 403: check whether key access is enabled and resource/network policy allows requests.
- 404: check deployment name and endpoint; 400: verify model/region supports Code Interpreter and upgrade the SDK if necessary.
- Code Interpreter incurs additional session charges alongside token costs; repeated independent calls may start separate containers. Azure automatically expires idle containers. Download generated files promptly. Use fictional data, not sensitive student or business records. Never share file IDs, container IDs or logs containing private information across users.
- API calls have not been run against Azure; the Python files have passed syntax validation. A live subscription, supported deployment and network access are required. The sample expected numerical results were independently checked.

## References
https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses
https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/responses
https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/code-interpreter
