from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

# 1. Database Configurations (Matches ingestion configuration)
CHROMA_DIR = "./rag/chroma.db"
COLLECTION_NAME = "documents"

# 2. Embeddings Model Initialization
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# 3. Connect to existing persistent Chroma store
# Note: Do NOT use Chroma.from_documents() here - that is for initial creation
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR,
)

# 4. Context Formatting Helper
def build_context(documents: list[Document]) -> str:
    if not documents:
        return "No relevant context found."
        
    return "\n\n".join(
        f"--- Source {i+1} (File: {doc.metadata.get('source', 'Unknown')}, Page: {doc.metadata.get('page', 0) + 1}) ---\n{doc.page_content}"
        for i, doc in enumerate(documents)
    )

# 5. Async Document Retrieval Function
async def retrieve_documents(query: str, k: int = 3) -> str:
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )
    # Correctly await the async invocation
    docs = await retriever.ainvoke(query)
    
    return build_context(docs)