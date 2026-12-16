# File Search in Microsoft Foundry — four practicals

Use the Azure OpenAI v1 resource endpoint and OpenAI Python SDK. These independent scripts demonstrate the same workflow as the supplied slide: create vector store, upload and index files, retrieve relevant passages, generate a grounded response. The original fictional policy files are plain text instead of PDF for easy editing; supported text-based PDFs can also be used by changing DOCUMENTS.

## Setup (Windows PowerShell)
1. Open https://ai.azure.com and select a project; deploy a model supporting the Responses API and file_search (e.g. GPT-5.2 where available). Note the exact deployment name and Azure OpenAI resource endpoint, not the project endpoint.
2. Open this extracted folder in VS Code. Install Python and Azure CLI if required.
3. Run `python -m venv .venv`, then `.\.venv\Scripts\Activate.ps1`, then `python -m pip install -r requirements.txt`.
4. Run `Copy-Item .env.example .env`, then edit the endpoint and MODEL_DEPLOYMENT. For Entra ID run `az login` and ensure your identity has the required Azure OpenAI data-plane permissions to perform inference and manage files/vector stores. API keys are optional and work only when enabled for the resource. Never commit .env.
5. Run any of the four files with `python <filename>`.

## Demo 1 — Basic file search (5–8 min)
`python 01_basic_file_search.py`
Expected: maximum taxi reimbursement $75 per ride. Receipt required. Tool used True if successful. Challenge: ask for hotel reimbursement ($150 per night).

## Demo 2 — Compare grounded and ungrounded (8–10 min)
`python 02_compare_grounding.py`
Expected: without search, model should acknowledge missing policy information; with search, it should identify $75. Exact wording may vary. Challenge: ask for a daily meal limit ($50).

## Demo 3 — Inspect retrieval (10–12 min)
`python 03_retrieved_chunks_and_citations.py`
Expected: $75 per ride; submit claims within 15 calendar days after trip. Inspect the query, result text, score and source file citations (when returned). Scores are relevance signals, not probabilities of answer correctness. The include parameter exposes retrieved passages; citations are separate output annotations. Small documents may be indexed as one chunk. Try a paraphrased query, then an unrelated question.

## Demo 4 — Interactive chatbot (15 min)
`python 04_multi_document_chatbot.py`
Ask: How much annual leave? (25 days). Follow up: How much can I carry forward? (5 days). Ask about lost laptops (report within 1 hour), meal limits ($50/day), and bonus policy (not provided). Type reset to clear local context; quit to exit and clean up. The model is instructed to avoid invented answers; verify its behavior.

## Troubleshooting and cleanup
- 401/403: check credentials, tenant, resource permissions, and whether key authentication is enabled. 404: check resource URL and exact deployment name. 400: confirm the selected model/deployment/region supports file search; check SDK version. 429: check quota and throttling.
- Each run uploads new files and creates a new vector store, and attempts cleanup in a finally block. If interrupted, or an upload fails before returning its ID, use the printed IDs, portal or SDK list methods to identify and delete only the lab-created resources; never delete shared files. Do not use sensitive data. Model inference and vector storage/search can incur charges. store=False avoids storing the response for later retrieval, but is not a promise of zero service retention.
- This is a direct Azure OpenAI Responses API exercise, not an Agent Service configuration or a custom Azure AI Search implementation. No separate embedding model deployment is needed for the hosted indexing workflow in the cited lab.
- Python syntax was checked locally. Live Azure calls were not tested; actual outputs depend on model/tool support, permissions and service behavior.

## Official references
- https://microsoftlearning.github.io/mslearn-ai-studio/Instructions/Exercises/04a-use-own-data.html
- https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/responses
