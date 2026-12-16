import os
from openai import OpenAI


# Connect to Azure OpenAI
client = OpenAI(
    base_url= 'https://ai-agents-project68359416-resource.openai.azure.com/',
    api_key= 'DNyewYWjhcWBn2C0qFdNIQ77U5pc8ixAKI3gCliKRMoSvImssuTKJQQJ99CLACfhMk5XJ3w3AAAAACOGPOa7'
)
model ='gpt-5.2'

# Create a vector store
vector_store = client.vector_stores.create(
    name="expenses-demo"
)
print("Vector store created:", vector_store.id)

# Upload and index the document
with open("documents/expenses_policy.txt", "rb") as file:
    uploaded_file = client.vector_stores.files.upload_and_poll(
        vector_store_id=vector_store.id,
        file=file
    )

print("File status:", uploaded_file.status)

# Ask a question using File Search
response = client.responses.create(
    model=model,
    instructions="Answer only from the uploaded document. Do not invent information.",
    input="What is the maximum amount I can claim for a taxi ride?",
    tools=[
        {
            "type": "file_search",
            "vector_store_ids": [vector_store.id]
        }
    ],
    tool_choice="required"
)

# Display the response
print(response.output_text)

# Delete the resources
client.vector_stores.delete(vector_store.id)
client.files.delete(uploaded_file.id)

print("Resources deleted.")