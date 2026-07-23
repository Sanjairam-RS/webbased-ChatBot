from fastapi  import FastAPI ,WebSocket 
from pydantic import BaseModel 
from chatbot import *
from chatwithmemory import run_llm
from Webscrape import webscrape
import random
app = FastAPI()
class prompt(BaseModel):
        prompt :str 

messages = [ {"role" : "system", "content" : "you are a personal assitant"}

                ]        

@app.get("/")
def home():
        return "Welcome to home page "
@app.post("/chat")
def chat( user_prompt : prompt  ):
        #  messages.append({"role": "user",content })
        #  return chatwithLLama(user_prompt.prompt)
         try :
                messages.append({"role" : "user","content": user_prompt.prompt })
                response = ollama.chat( model = "Llama3.2",messages= messages)
                model_response = response['message']['content']
                

                messages.append({"role": "assistant" , 'content' : model_response})
                return {
                        model_response}
         except Exception as err:

                return model_response
@app.websocket("/lamachat")
async def llamawithmemeory(websocket : WebSocket):
        await websocket.accept()

        while True :
                inp_prompt = await websocket.receive_text()
                response = run_llm(inp_prompt)
                await websocket.send_text(response)

@app.websocket("/ws")
async def web_endpoint(websocket : WebSocket):
        await websocket.accept()
        while True:
                data = await websocket.receive_text()
                print("The cilent says",data)
                response = f"processed {data}"
                await websocket.send_text(response)
@app.get("/hellopostman")
def postman():
        return random.randint(1,100)
@app.websocket("/chatwithwebsearch")
async def chatwithwebscraper(websocket : WebSocket) :
        await websocket.accept()
        while True: 
                prompt = await websocket.receive_text()
                response = webscrape(prompt)
                await websocket.send_text(response)

