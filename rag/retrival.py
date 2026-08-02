from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

embedings = OllamaEmbeddings(model="nomic-embed-text")
vector_store = Chroma.from_documents(documents=chunks,
                                      embedding= embedings,
                                      persist_directory="./chroma.db")

retriver = vector_store.as_retriever(search_type="similarity",search_kwargs={"k":3})
question = "What is the main purpose of the agentic system?"
ret = retriver.invoke(question)
print(ret[0].page_content)