
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import chromadb

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Connect to ChromaDB
chroma_client = chromadb.PersistentClient(path="./chroma_db")

collection = chroma_client.get_collection(
    name="documind_documents"
)


def get_answer(question,document_id=None):

    # Step 1: Convert question into embedding
    embedding_response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    query_embedding = embedding_response.embeddings[0].values

    # Step 2: Retrieve relevant chunks
    if document_id:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=3,
            where={"document_id":document_id}
        )
    else:
        results=collection.query(
            query_embeddings=[query_embedding],
            n_results=3
        )

    retrieved_chunks = results["documents"][0]
    if not retrieved_chunks:
        return "No relevant information found in the document"

    # Step 3: Combine retrieved chunks
    context = "\n\n".join(retrieved_chunks)

    # Step 4: Create prompt
    prompt = f"""
    You are DocuMind, an AI document assistant.

    Answer the user's question using only the
    information provided in the context.

    If the answer is not available in the context,
    clearly say that the information is not found
    in the uploaded document.

    Context:
    {context}

    User Question:
    {question}

    Answer:
    """

    # Step 5: Generate answer using Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# Test the RAG application
if __name__ == "__main__":

    while True:

        question = input("\nAsk DocuMind (type exit to stop): ")

        if question.lower() == "exit":
            print("Thank you for using DocuMind!")
            break

        answer = get_answer(question)

        print("\nDocuMind Answer:")
        print(answer)
