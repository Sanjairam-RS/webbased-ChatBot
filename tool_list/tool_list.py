from langchain.tools import tool 
from rag.retrival import retrieve_documents
from src.ppt_agent.agent import ppt_agent
from src.ppt_agent.PPT_tool import create_presentation
from langchain_community.tools import DuckDuckGoSearchRun

@tool
async def rag_using_pdf_tool(query :str , k :int=3) -> str:
    """Search the internal knowledge base (Chroma vector store) for previously
    ingested documents. Use this for domain-specific questions about content
    you already have indexed. Does NOT have live/current information."""
    match_docs = await  retrieve_documents(query=query, k=k)
    return match_docs

@tool
async def web_search_tool(querry : str) -> str:
    """Search the web for current information. Use this for questions about
    current events or information that is not in your internal knowledge base."""
    search = DuckDuckGoSearchRun()
    return await search.ainvoke(querry)



tools_defined = [rag_using_pdf_tool, web_search_tool, create_presentation]