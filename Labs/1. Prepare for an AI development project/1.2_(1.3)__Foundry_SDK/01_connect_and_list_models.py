"""Demo 01: Connect to Foundry Project and list deployments."""
#Install azure CLI:  winget install --exact --id Microsoft.AzureCLI
import os
from dotenv import load_dotenv
from azure.identity import AzureCliCredential
from azure.ai.projects import AIProjectClient

#load_dotenv()
#endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
endpoint = "https://project68287655-resource.services.ai.azure.com/api/projects/Project68287655"


try:
    print("Authenticating with Azure CLI...")
    credential = AzureCliCredential()
    print("Connecting to Foundry Project...")

    with AIProjectClient(
        endpoint=endpoint,
        credential=credential
    ) as project_client:

        print("Project endpoint:", endpoint)
        print("\nRetrieving model deployments...")
        for deployment in project_client.deployments.list():
            print("-", deployment.name)

        print("\nDeployment list completed successfully!")

except Exception as e:
    print("\nError Type:", type(e).__name__)
    print("Error Details:", str(e))
