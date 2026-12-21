
import os
import traceback
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient


def main():
    try:
        # 1. Clear the console
        os.system("cls" if os.name == "nt" else "clear")

        # 2. Load configuration settings
        load_dotenv()

        foundry_endpoint = os.getenv("FOUNDRY_ENDPOINT")
        agent_name = os.getenv("AGENT_NAME")

        # Validate configuration
        if not foundry_endpoint or not agent_name:
            raise ValueError("Check FOUNDRY_ENDPOINT and AGENT_NAME in .env")

        print("Connecting to Microsoft Foundry...")
        print("Agent:", agent_name)

        # 3. Create the project client
        project_client = AIProjectClient(
            endpoint=foundry_endpoint,
            credential=DefaultAzureCredential()
        )

        # 4. Get the OpenAI client
        openai_client = project_client.get_openai_client()

        agent_reference = {
            "agent_reference": {
                "name": agent_name,
                "type": "agent_reference"
            }
        }

        print("Connected successfully!")

        # 5. Start the conversation
        while True:
            prompt = input("\nUser prompt (or type exit): ")
            if prompt.lower().strip() == "exit":
                break

            # 6. Send the prompt to the agent
            response = openai_client.responses.create(
                input=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                extra_body=agent_reference
            )

            # 7. Handle MCP tool approval requests
            for _ in range(10):
                approvals = []
                for item in response.output:
                    if item.type == "mcp_approval_request":

                        print("\nMCP tool approval required")
                        print("Server:", item.server_label)
                        print("Tool:", item.name)
                        print("Arguments:", item.arguments)

                        decision = input(
                            "Approve tool execution? (y/n): "
                        ).strip().lower()

                        approvals.append({
                            "type": "mcp_approval_response",
                            "approval_request_id": item.id,
                            "approve": decision == "y"
                        })

                # No pending approvals
                if not approvals:
                    break

                # Send approval and continue execution
                response = openai_client.responses.create(
                    previous_response_id=response.id,
                    input=approvals,
                    extra_body=agent_reference
                )

            # 8. Display the final response
            print("\nResponse Status:", response.status)

            if response.output_text:
                print(f"\n{agent_name}:")
                print(response.output_text)

            else:
                print("\nNo text response received.")

                print("\nResponse Output Types:")
                for item in response.output:
                    print(item.type)

                print("\nDetailed Response:")
                print(response.model_dump_json(indent=2))

    except Exception as ex:
        print("\nError:", ex)
        traceback.print_exc()


if __name__ == "__main__":
    main()
