
import os
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
import uuid

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = chroma_client.get_or_create_collection(
    name="documind_documents"
)



def process_pdf(filepath):

    # 1. Generate a unique ID for this document
    document_id = str(uuid.uuid4())

    # 2. Extract text from PDF
    reader = PdfReader(filepath)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    if not text.strip():
        raise ValueError("No readable text found in PDF")

    # 3. Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_text(text)

    print("Total chunks:", len(chunks))

    # 4. Generate embeddings
    embeddings = []

    for i, chunk in enumerate(chunks):

        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT"
            )
        )

        embeddings.append(
            response.embeddings[0].values
        )

        print(f"Processed chunk {i+1}/{len(chunks)}")

    # 5. Prepare metadata
    metadatas = []

    for i in range(len(chunks)):
        metadatas.append({
            "document_id": document_id,
            "source": os.path.basename(filepath),
            "filepath": filepath,
            "chunk": i
        })

    # 6. Store vectors in ChromaDB
    collection.upsert(
        ids=[
            f"{document_id}_chunk_{i}"
            for i in range(len(chunks))
        ],
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def get_all_documents():

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        if not metadata:
            continue

        document_id = metadata.get("document_id")
        filename = metadata.get("source","unknown document")
        #skip older records without document_id
        if not document_id:
            continue
        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": filename,
                "total_chunks": 0
            }

        documents[document_id]["total_chunks"] += 1

    return list(documents.values())



def delete_document(document_id):
    results = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    if not results["ids"]:
        return False

    # Get the PDF path before deleting metadata
    filepath = None

    for metadata in results["metadatas"]:
        if metadata and metadata.get("filepath"):
            filepath = metadata["filepath"]
            break

    # Delete document chunks from ChromaDB
    collection.delete(ids=results["ids"])

    # Delete the actual PDF
    if filepath and os.path.exists(filepath):
        os.remove(filepath)

    return True


