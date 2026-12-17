import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
#load API key
load_dotenv()
api_key=os.getenv("GEMINI_API_KEY")
#create Gemini client
client=genai.Client(api_key=api_key)
#sample text chunks
chunks=["python is a programming language.",
        "Python is used in Artificial Intelligence.",
        "SQL is used to manage databases."]
#generate embeddings
response=client.models.embed_content(
    model="gemini-embedding-001",
    contents=chunks,
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT"
    )
)

# Display embeddings
for i, embedding in enumerate(response.embeddings):
    print(f"\nEmbedding {i+1}:")
    print(embedding.values[:5])

    print("Vector dimensions:", len(embedding.values))


