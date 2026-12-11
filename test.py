

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="nomic-embed-text")

vectorstore = Chroma(
    persist_directory="./rag/chroma.db",
    collection_name="documents",
    embedding_function=embeddings,
)

print("Number of chunks:", vectorstore._collection.count())