from fastapi  import FastAPI ,WebSocket ,UploadFile ,File , HTTPException 
from pydantic import BaseModel 
from chatbot import *
from chatwithmemory import run_llm
from Webscrape import webscrape
from rag.file_detect import detect_file_type
from rag.ragpipeline import  ingest_file ,retrieve_documnets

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

@app.websocket("/chatwithwebsearch")
async def chatwithwebscraper(websocket : WebSocket) :
        await websocket.accept()
        while True: 
                prompt = await websocket.receive_text()
                response = webscrape(prompt)
                await websocket.send_text(response)

@app.post("/uploadfile"):
async def upload_file(file : UploadFile = File(...)):
        file_type = detect_file_type(await file.read())
        if file_type == "application/pdf":
            return await ingest_file(file)
        else:
            raise HTTPException(status_code=400, detail="Error during file upload may be extension error")
