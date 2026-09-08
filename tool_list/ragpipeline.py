import json
import os
from fastapi import UploadFile
from langchain_core.documents import Document
from langchain_community.document_loaders.parsers.pdf import PyMuPDFParser
from langchain_core.documents.base import Blob
from langchain_text_splitters import RecursiveCharacterTextSplitter, RecursiveJsonSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

CHROMA_DIR = "./rag/chroma.db"
COLLECTION_NAME = "documents"

# embeddings = HuggingFaceEmbeddings(model_name ="BAAI/bge-m3",
#                                      model_kwargs = {'device' : 'cpu '} ,
#                                      encode_kwargs = {'normalize_embeddings' : True})
embeddings = OllamaEmbeddings(model="nomic-embed-text") 
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR,
)

# Text splitter for unstructured narrative (PDFs, TXT)
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

# JSON splitter to keep key-value pairs intact
json_splitter = RecursiveJsonSplitter(max_chunk_size=1000)


async def ingest_file(file: UploadFile):
    file_bytes = await file.read()
    filename = file.filename.lower()
    
    chunks: list[Document] = []

    # ------------------------------------------------------------------
    # 1. Process JSON Files
    # ------------------------------------------------------------------
    if filename.endswith(".json"):
        json_data = json.loads(file_bytes.decode("utf-8"))
        # Splitting JSON while keeping structural integrity
        json_chunks = json_splitter.split_json(json_data)
        
        # Convert dictionary chunks to LangChain Document objects
        chunks = [
            Document(
                page_content=json.dumps(chunk),
                metadata={"source": file.filename, "type": "json"}
            )
            for chunk in json_chunks
        ]
        pages_count = 1

    # ------------------------------------------------------------------
    # 2. Process Plain Text Files (.txt, .md)
    # ------------------------------------------------------------------
    elif filename.endswith((".txt", ".md")):
        text_content = file_bytes.decode("utf-8")
        doc = Document(
            page_content=text_content,
            metadata={"source": file.filename, "type": "text"}
        )
        chunks = text_splitter.split_documents([doc])
        pages_count = 1

    # ------------------------------------------------------------------
    # 3. Process PDF Documents
    # ------------------------------------------------------------------
    else:
        blob = Blob.from_data(data=file_bytes, path=file.filename)
        parser = PyMuPDFParser(mode="page")
        documents = list(parser.lazy_parse(blob))
        
        chunks = text_splitter.split_documents(documents)
        pages_count = len(documents)

    # Add all generated chunks to Chroma DB
    vector_store.add_documents(chunks)

    return {
        "filename": file.filename,
        "pages_or_records": pages_count,
        "chunks": len(chunks),
    }

def ingest_text_file(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    doc = Document(
        page_content=text,
        metadata={"source": os.path.basename(file_path), "type": "text"}
    )
    
    chunks = text_splitter.split_documents([doc])
    vector_store.add_documents(chunks)
    print(f"✅ Ingested TXT: {file_path} ({len(chunks)} chunks)")


def ingest_json_file(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Convert JSON structure directly into LangChain Documents
    docs = json_splitter.create_documents(texts=[data])
    
    # Add metadata to each generated Document
    for doc in docs:
        doc.metadata["source"] = os.path.basename(file_path)
        doc.metadata["type"] = "json"

    vector_store.add_documents(docs)
    print(f"✅ Ingested JSON: {file_path} ({len(docs)} chunks)")

ingest_text_file("/home/user/Langchain_Projects/chatbot/sih dataset /dataset0.txt")