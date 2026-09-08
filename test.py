from langchain_nvidia_ai_endpoints import ChatNVIDIA
import dotenv

dotenv.load_dotenv()  

client = ChatNVIDIA(
  model="nvidia/nemotron-3.5-lightning-30b-a3b",
  api_key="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", 
  temperature=1,
  top_p=0.95,
  max_tokens=16384,
  reasoning_budget=16384,
  chat_template_kwargs={"enable_thinking":True},
)

for chunk in client.stream([{"role":"user","content":"Write a limerick about the wonders of GPU computing."}]):
  
    if chunk.additional_kwargs and "reasoning_content" in chunk.additional_kwargs:
      print(chunk.additional_kwargs["reasoning_content"], end="")
  
    print(chunk.content, end="")

