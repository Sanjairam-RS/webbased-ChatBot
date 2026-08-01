from langchain.chat_models import init_chat_model
from pprint import pprint

model = init_chat_model(model_provider="ollama",model="qwen3:8b")

response = model.invoke("what is the capital of moon?")
pprint(response)