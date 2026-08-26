from langchain_core.documents import Document
from langchain_community.document_loaders.parsers.pdf import PyMuPDFParser
from langchain_core.documents.base import Blob
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


CHROMA_DIR = "./rag/chroma.db"
COLLECTION_NAME = "documents"


embeddings = OllamaEmbeddings(model="nomic-embed-text")


vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR,
)


splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200,)


async def ingest_file(file):

    file_bytes = await file.read()

    blob = Blob.from_data(
        data=file_bytes,
        path=file.filename,
    )

    parser = PyMuPDFParser(mode="page")

    documents = list(
        parser.lazy_parse(blob)
    )

    chunks = splitter.split_documents(documents)

    vector_store.add_documents(chunks)

    return {
        "filename": file.filename,
        "pages": len(documents),
        "chunks": len(chunks),
    }

async def retrieve_documents(query :str , k :int=3):
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k":k})
    docs =  retriever.ainvoke(query)
    return build_context(docs)


def build_context(documents: list[Document]) -> str:
    # Formats the document content into a single prompt-ready string
    return "\n\n".join(``
        f"--- Source {i+1} ({doc.metadata.get('source', 'Unknown')}) ---\n{doc.page_content}"
        for i, doc in enumerate(documents)
    )