
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import chromadb

# Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Connect to existing ChromaDB
chroma_client = chromadb.PersistentClient(path="./chroma_db")

collection = chroma_client.get_collection(
    name="documind_documents"
)

# Get user question
question = input("Ask a question about your document: ")

# Convert question into embedding
response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=question,
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_QUERY"
    )
)

query_embedding = response.embeddings[0].values

# Search similar chunks
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3
)

# Display retrieved information
print("\nRelevant information:")

for i, document in enumerate(results["documents"][0]):
    print(f"\nResult {i+1}:")
    print(document)
