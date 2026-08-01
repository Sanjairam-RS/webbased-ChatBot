from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from datetime import datetime
import uuid
from openai import OpenAI



llm = ChatOllama(model="qwen3:8b")
search = DuckDuckGoSearchRun()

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

memory = InMemorySaver()

agent = create_react_agent(
    model=llm,
    tools=[search],
    prompt=system_prompt,        # <-- use 'prompt' here
    checkpointer=memory
)

thread_id = str(uuid.uuid4())

def webscrape(user_prompt: str):
    user_prompt = user_prompt.strip()
    response = agent.invoke(
        {"messages": [("user", user_prompt)]},
        config={
            "configurable": {"thread_id": thread_id}
        }
    )
    return response["messages"][-1].content
