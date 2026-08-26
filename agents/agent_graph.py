from langchain_ollama import ChatOllama
from langchain.agents import create_agent 
from langchain.messages import HumanMessage


llm = ChatOllama(model="qwen3:8b")
agent = create_agent(llm)
response = agent.invoke(
            {
                "messages": [HumanMessage(content="what is the capital of moon?")]
            }

            )
print(response)