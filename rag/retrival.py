from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings 
from langchain_core.tools  import tool
CHROMA_DIR = "./rag/chroma.db"
COLLECTION_NAME = "documents"

# embeddings = HuggingFaceEmbeddings(model_name ="BAAI/bge-m3",
#                                      model_kwargs = {'device' : 'cpu '} ,
#                                      encode_kwargs = {'normalize_embeddings' : True})

# Connect to the persisted database on disk
embeddings = OllamaEmbeddings(model="nomic-embed-text") 
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR,
)

def build_context(documents: list[Document]) -> str:
    if not documents:
        return "No relevant context found."

    return "\n\n".join(
        f"--- Source {i+1} (File: {doc.metadata.get('source', 'Unknown')}, Page: {doc.metadata.get('page', 0) + 1}) ---\n{doc.page_content}"
        for i, doc in enumerate(documents)
    )

async def retrieve_documents(query: str, k: int = 3) -> str:
    """
    Search the document knowledge base and return
    the most relevant context for answering the user's question.
    """
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )
    docs = await retriever.ainvoke(query)
    return build_context(docs)