from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Import from your custom-named file
from tool_list.ragpipeline import ingest_file
from rag.retrival import retrieve_documents

app = FastAPI()

# Initialize LLM and Prompt Chain
llm = ChatOllama(model="qwen3:8b", temperature=0.5)

prompt = ChatPromptTemplate.from_template("""
You are a PMBF e-governace chatbot  assistant act like professional person, give conversational answer if nothing comlicated is asked to you . Answer the user's question with the provided context try to give maximum answers from your database .
only if the answer needs to refer the context proceed with the following rule :If you do not know the answer based on the context, say "I don't know based on the provided documents."
if answer can be found in the context, provide a concise and accurate response based on the information available.
if the querry not required for context, answer the question based on your knowledge and expertise.
YOU REPLY IN THE LANGUAGE OF THE QUESTION. REMEMBER YOUR A MULTILINGUAL CHATBOT WHO CAN RESPOND IN 22 OFFICIAL LANGUAGES OF INDIA.
STRICTLY DO NOT ANSWER IF THE QUERRY IS NOT ABOUT GOVERNMENT SCHEMES  
Context:
{context}

Question:
{question}
""")

rag_chain = prompt | llm | StrOutputParser()


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """HTTP Endpoint to upload PDF files."""
    return await ingest_file(file)


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # 1. Receive question frame from Postman
            query = await websocket.receive_text()

            # 2. Retrieve context asynchronously
            context_text = await retrieve_documents(query, k=3)

            # 3. Generate the FULL response at once (no streaming chunks)
            full_answer = await rag_chain.ainvoke({
                "context": context_text,
                "question": query
            })

            # 4. Send a SINGLE clean JSON response back to Postman
            await websocket.send_json({
                "query": query,
                "answer": full_answer
            })

    except WebSocketDisconnect:
        print("Postman client disconnected and llm ran  ")