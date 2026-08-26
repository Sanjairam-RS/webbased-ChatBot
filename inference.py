 rom  langchain_ollama import ChatOllama 
from langchain_community.tools import DuckDuckGoSearchRun 
from langchain_core.prompts  import ChatPromptTemplate
from langgraph.prebuilt import create_react_agent 
from langchain_core.utils.uuid import uuid7
from langgraph.checkpoint.memory  import InMemorySaver 
import os
from datetime import datetime 
from dotenv import load_dotenv 
from langfuse.callback import CallbackHandler
from schemas import prompt

load_dotenv()

langfuse_handler = CallbackHandler(
secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
public_key= os.getenv("LANGFUSE_PUBLIC_KEY"),
host = os.getenv("LANGFUSE_BASE_URL")
)


print(langfuse_handler.auth_check())

llm = ChatOllama(model="qwen3:8b")
 
system_prompt =  f"""
You are a web-assisted AI assistant.
 
Rules:
 ALWAYS QUERRY THE SEARCH TOOL WITH A STRING FORMAT , DO NOT USE JSON FORMATING TO CALL THE TOOL USE STRICT STRING FORMAT  .
Today's date is {datetime.now().strftime("%Y-%m-%d")}.
1. When a tool returns information, ALWAYS use that information.
2. Never ignore tool output.
3. Only say "I couldn't find relevant information" if the tool returns no results or an empty response.
4. Summarize the search results in your own words.
5. If the search contains multiple results, combine them into one coherent answer.
6. Mention the source names when available.
7. Do not invent facts that are not present in the tool output.

"""
search = DuckDuckGoSearchRun()

tool_list = []
agent = create_agent(model = llm , tools= [search], system_prompt=system_prompt , checkpointer = InMemorySaver()  )

thread_id = str(uuid7())

def webscrape(user_prompt : prompt ):

    
    user_prompt = user_prompt.strip()

    response = agent.invoke({
        "messages": [("user", user_prompt)]
    },
        config = 
            {
               "callbacks" :[langfuse_handler],
             "configurable": {"thread_id" : thread_id }
        
        }
    )
    return response["messages"][-1].content 
