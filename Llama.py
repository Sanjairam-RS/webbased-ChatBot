from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

model = OllamaLLM(model = "Llama3.2")
prompt_template = """say good evening and answer the  following {user_prompt} role : {role} """

prompt = ChatPromptTemplate.from_template(prompt_template)
chain = prompt | model 
promptllm = input("Enter the prompt : ")
response = chain.invoke({   'role' : "Personal assitant",
                            'user_prompt' : "{promptllm}"
                           })
print(response)