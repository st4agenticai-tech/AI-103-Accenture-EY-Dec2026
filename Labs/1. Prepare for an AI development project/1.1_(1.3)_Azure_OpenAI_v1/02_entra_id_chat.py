"""Demo 02: Keyless Chat Completions using Microsoft Entra ID.
Run this file from the lab folder after configuring .env.
"""

from openai import OpenAI
from azure.identity import InteractiveBrowserCredential
from azure.identity import get_bearer_token_provider

# Azure OpenAI configuration
base_url = "https://project68333163-resource.openai.azure.com/openai/v1"
deployment = "gpt-5.2"
scope = "https://ai.azure.com/.default"

try:
    print("Step 1: Starting authentication...")
    credential = InteractiveBrowserCredential(timeout=120)
    
    print("Step 2: Please sign in through the browser...")
    # Verify token generation
    token = credential.get_token(scope)

    print("Step 3: Access token generated successfully!")
    token_provider = get_bearer_token_provider(
        credential, scope
    )

    # Initialize OpenAI client
    client = OpenAI(
        base_url=base_url,
        api_key=token_provider,
        timeout=60.0,
        max_retries=0
    )

    print("Step 4: OpenAI client created successfully!")
    print("Step 5: Sending request to GPT-5.2...")

    completion = client.chat.completions.create(
        model=deployment,
        messages=[
            {
                "role": "user",
                "content": "Explain Microsoft Entra ID in simple language."
            }
        ]
    )

    print("Step 6: Response received successfully!")
    print("\nAI Response:")
    print(completion.choices[0].message.content)

except Exception as e:
    print("\nError Type:", type(e).__name__)
    print("Error Details:", str(e))
