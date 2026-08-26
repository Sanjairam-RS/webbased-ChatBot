from langchain.tools import tool 
from .ragpipeline import retrieve_documents

@tool
async def rag_using_pdf_tool(query :str , k :int=3) -> str:
    """Search the internal knowledge base (Chroma vector store) for previously
    ingested documents. Use this for domain-specific questions about content
    you already have indexed. Does NOT have live/current information."""
    match_docs = await  retrieve_documents(query=query, k=k)

@tool
async def web_search_tool(querry : str) -> str:
    """Search the web for current information. Use this for questions about
    current events or information that is not in your internal knowledge base."""
    search = DuckDuckGoSearchRun()
    return await search.ainvoke(querry)

tools = [rag_using_pdf_tool, web_search_tool]