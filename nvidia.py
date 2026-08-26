from langfuse.openai import OpenAI
import os
from dotenv import load_dotenv
from tool_list.tool_list  import tools
from schemas import prompt 

from langchain_core.utils.function_calling import convert_to_openai_tool 
from openai import AsyncOpenAI
from fastapi.responses import StreamingResponse
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="e-governace chatbot", description="A chatbot for e-governance", version="1.0.0")

# Allow origins for local Expo development
origins = [
    "http://localhost:8081",     # Standard Expo Web / Metro Bundler port
    "http://localhost:19006",    # Legacy Expo Web port
    "http://127.0.0.1:8081",
    # Allow local IP connections (useful when testing on physical devices)
    # e.g., "http://192.168.1.50:8081"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],         # Use ["*"] for local dev to avoid network blockages
    allow_credentials=True,
    allow_methods=["*"],         # Allow GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],         # Allow headers like Authorization, Content-Type
)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "FastAPI connected to Expo!"}

client = AsyncOpenAI(
    api_key=os.environ.get("NVIDIA_API_KEY"),
    base_url="https://integrate.api.nvidia.com/v1",
)
MODEL = "meta/llama-3.3-70b-instruct"



@app.post("/api/chat")
async def chatwithbot(data: prompt):
    async def generate_stream():
        # Enable stream=True in the API call
        stream = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": data.prompt}],
            stream=True,
            timeout=60.0
        )
        # Yield tokens chunk by chunk as they arrive from NVIDIA/OpenAI
        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content

    # Return as a text stream
    return StreamingResponse(generate_stream(), media_type="text/plain")

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "FastAPI connected to Expo!"}