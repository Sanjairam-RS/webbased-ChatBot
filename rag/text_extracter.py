from pathlib import Path
from langchain_core.documents.base import Blob 
from langchain_community.document_loaders.parsers.pdf import PyMuPDFParser
from langchain_text_splitters import RecursiveCharacterTextSplitter 
from langchain_ollama import OllamaEmbeddings 
from langchain_chroma import Chroma 

current_dir = Path(__file__).parent
target_file = current_dir /'agenticsystem.pdf'

blob = Blob.from_path(target_file)
parser = PyMuPDFParser(mode="page")
content = parser.parse(blob)
# print(content)

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks = splitter.split_documents(content)

embeddings = OllamaEmbeddings(model="nomic-embed-text")

vector_store = Chroma.from_documents(documents= chunks,
                                      embedding= embeddings,
                                      persist_directory= "./chroma.db" )
                                                   

retriver = vector_store.as_retriever(search_type="similarity",search_kwargs={"k":3})
question = "What is the main purpose of the agentic system?"
ret = retriver.invoke(question)
print(ret[0].page_content)