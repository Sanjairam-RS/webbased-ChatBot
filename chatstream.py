from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate , MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory 
from langchain_community.chat_message_histories import ChatMessageHistory 
#import pyttsx3 

#engine = pyttsx3.init(driverName=)

model = OllamaLLM(model= "llama3.2",streaming = True )

prompt = ChatPromptTemplate.from_messages([("system : you are a personal assitant "),
                                            MessagesPlaceholder(variable_name="history"),
                                            ("human", "{user_prompt}")]
                                         )

chain = prompt | model 
store = {}
def get_session_history(session_id : str ):
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

chat = RunnableWithMessageHistory(chain , get_session_history, input_messages_key="user_prompt",history_messages_key="history")
config = {"configurable": {"session_id" : "123"}}
def run_llm(inp : str ):
    # while True :

        
    #     if inp.lower().strip() == 'q':
    #         break

        response = chat.invoke({"user_prompt":  inp },config = config)
        return response 
while True :

        inp = input("\nEnter your prompt : ")
        
        if inp.lower().strip() == 'q':
            break
        response = run_llm(inp)
        for chunk in chat.stream({"user_prompt":inp} ,  config={"configurable": {"session_id": "123"}} ):
            print(chunk, end="", flush= True)