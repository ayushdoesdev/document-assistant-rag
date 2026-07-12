import warnings
from pathlib import Path

warnings.filterwarnings(
    "ignore",
    message=r"`langchain-community` is being sunset.*",
    category=DeprecationWarning,
)

from langchain_community.document_loaders.pdf import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore

from pinecone import Pinecone, ServerlessSpec

from .config import (
    GOOGLE_API_KEY,
    PINECONE_API_KEY,
    PINECONE_INDEX
)

# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

# Embedding model
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GOOGLE_API_KEY
)


def ingest_documents(pdf_path: str):
    """
    Ingest a PDF document into Pinecone vector store
    
    Args:
        pdf_path: Path to the PDF file to ingest
    """
    # Load PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    
    # Split PDF
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=150
    )
    
    chunks = splitter.split_documents(documents)
    
    print(f"Chunks Created : {len(chunks)}")
    
    # Create index if it doesn't exist
    existing_indexes = [idx.name for idx in pc.list_indexes().indexes]
    if PINECONE_INDEX not in existing_indexes:
        pc.create_index(
            name=PINECONE_INDEX,
            dimension=3072,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
    
    # Upload to Pinecone
    vector_store = PineconeVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        index_name=PINECONE_INDEX,
        pinecone_api_key=PINECONE_API_KEY,
    )
    
    print(f"Documents uploaded successfully to index '{PINECONE_INDEX}'")
    return len(chunks)


if __name__ == "__main__":
    # Ingest the default employee handbook
    pdf_path = str(Path(__file__).resolve().parent.parent / "data" / "employee-handbook.pdf")
    ingest_documents(pdf_path)

