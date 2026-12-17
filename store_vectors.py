
import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from google import genai
from google.genai import types
import chromadb

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Read PDF
reader = PdfReader("sample.pdf")

text = ""

for page in reader.pages:
    page_text = page.extract_text()
    if page_text:
        text += page_text + "\n"

# Split text into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_text(text)

if not chunks:
    raise ValueError("No text found in PDF")

print("Total chunks:", len(chunks))

# Generate embeddings
response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=chunks,
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT"
    )
)

embeddings = [
    item.values for item in response.embeddings
]

# Create persistent ChromaDB database
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

# Create collection
collection = chroma_client.get_or_create_collection(
    name="documind_documents"
)

# Store chunks and embeddings
ids = [f"chunk_{i}" for i in range(len(chunks))]

collection.upsert(
    ids=ids,
    documents=chunks,
    embeddings=embeddings,
    metadatas=[
        {"source": "sample.pdf", "chunk": i}
        for i in range(len(chunks))
    ]
)

print("Embeddings stored successfully!")

print("Total stored records:", collection.count())
