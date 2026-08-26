from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.prebuilt import create_react_agent  # LangGraph, not legacy langchain.agents
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import os
from datetime import datetime
from dotenv import load_dotenv
from langfuse.callback import CallbackHandler
import uuid  # standard library

load_dotenv()

langfuse_handler = CallbackHandler(
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    host=os.getenv("LANGFUSE_BASE_URL")
)

print(langfuse_handler.auth_check())

llm = ChatOllama(model="qwen3:8b")
search = DuckDuckGoSearchRun()

# Build proper system prompt with today's date
today = datetime.now().strftime("%Y-%m-%d")

system_prompt = f"""You are a web-assisted AI assistant.

Rules:
1. ALWAYS QUERY THE SEARCH TOOL WITH A STRING FORMAT, DO NOT USE JSON FORMATTING.
2. Today's date is {today}.
3. When a tool returns information, ALWAYS use that information.
4. Never ignore tool output.
5. Only say "I couldn't find relevant information" if the tool returns no results.
6. Summarize search results in your own words.
7. Combine multiple results into one coherent answer.
8. Mention source names when available.
9. Do not invent facts not present in tool output."""

# Create LangGraph agent with memory
memory = InMemorySaver()
agent = create_react_agent(
    model=llm,
    tools=[search],
    state_modifier=system_prompt,  # or use prompt=... for more complex templates
    checkpointer=memory
)

thread_id = str(uuid.uuid4())  # or uuid7 if you have the uuid7 package installed

def webscrape(user_prompt: str):
    user_prompt = user_prompt.strip()
    
    response = agent.invoke(
        {"messages": [("user", user_prompt)]},
        config={
            "callbacks": [langfuse_handler],
            "configurable": {"thread_id": thread_id}
        }
    )
    return response["messages"][-1].content