from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware 
from openai import AsyncOpenAI
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json 
from src.ppt_agent.agent import ppt_agent, build_ppt_graph
from tool_list.ragpipeline import ingest_file
from rag.retrival import retrieve_documents
from tool_list.tool_list import tools_defined
import asyncio
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Command
from providers import get_llm
from psycopg_pool import AsyncConnectionPool
#from langfuse.langchain import CallbackHandler
from langchain.agents.middleware import HumanInTheLoopMiddleware 
import re 



load_dotenv()


DATABASE_URL = os.environ["DATABASE_URL"]







thread_id = "test_conversation1"  
BOUNDARY_RE = re.compile(r'([.!?]+[\s\n]+|\n\n+)')




llm = get_llm(provider="google", model="gemini-3.5-flash-lite")






system_prompt="""
You are a helpful assistant.

You have access to:

- A document retrieval tool for searching user-ingested documents.
- A web search tool for current or external information.
- A presentation creation tool for generating PowerPoint presentations.

When the user asks about information that may be contained in an ingested document,
use the document retrieval tool before answering.

When current or external information is required, use the web search tool.

When the user explicitly requests a presentation, use the presentation creation tool.

Do not claim that you do not have access to a document before attempting document retrieval.
Do not claim information came from a document unless the document retrieval tool actually returned relevant content.
"""



@asynccontextmanager
async def lifespan(app: FastAPI):
    
    pool = AsyncConnectionPool(
        conninfo=DATABASE_URL,
        max_size=20,
        kwargs={"autocommit": True}
    )
    
    
    async with pool:
        checkpointer = AsyncPostgresSaver(pool)
        await checkpointer.setup()

        app.state.checkpointer = checkpointer
        build_ppt_graph(llm)
       
        app.state.agent = create_agent(
            model=llm,
            tools=tools_defined,
            system_prompt=system_prompt,
            checkpointer=checkpointer,
            middleware = [
                            HumanInTheLoopMiddleware(
                                interrupt_on = { "rag_using_pdf_tool" : False, 
                                                    "web_search_tool" : False,
                                                    "create_presentation" : True
                                                 }
                            )
                         ]
        )

        yield

app = FastAPI(lifespan= lifespan)

app.add_middleware(CORSMiddleware,allow_origins=["*"],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"]
)

@app.get("/")
async def root():
    return {"message": "Hello, World!"}



@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    result = await ingest_file(file)
    return { "message " : result }




@app.websocket("/ws/{thread_id}")
async def websocket_endpoint(websocket: WebSocket, thread_id: str):
    await websocket.accept()
    config = {
        "configurable": {"thread_id": thread_id},
        "metadata": {
            "langfuse_session_id": thread_id,
        },
    }
    try:
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)

            if data.get("type") == "resume":
                decision = {"type": data["decision"]}
                if data["decision"] == "reject":
                    decision["message"] = data.get(
                        "message", "User rejected the action."
                    )
                graph_input = Command(resume={"decisions": [decision]})
            else:
                graph_input = {
                    "messages": [{"role": "user", "content": data["message"]}]
                }

            try:
                if app.state.agent is None:
                    raise RuntimeError("Agent not initialized. Lifespan may not have completed.")

                print(f"[WebSocket] Starting astream for thread {thread_id}")

                async def _stream():
                    chunk_count = 0
                    async for chunk in app.state.agent.astream(
                        graph_input,
                        config=config,
                        stream_mode="updates",
                    ):
                        chunk_count += 1
                        # Log structure of first few chunks for diagnosis.
                        if chunk_count <= 5:
                            sample = {}
                            for k, v in chunk.items():
                                if isinstance(v, dict):
                                    msgs = v.get("messages", [])
                                    sample[k] = {
                                        "num_messages": len(msgs),
                                        "first_type": type(msgs[0]).__name__ if msgs else None,
                                    }
                                else:
                                    sample[k] = type(v).__name__
                            print(
                                f"[WebSocket] chunk {chunk_count}: keys={list(chunk.keys())} sample={sample}"
                            )

                        if "__interrupt__" in chunk:
                            action = chunk["__interrupt__"][0].value["action_requests"][0]
                            await websocket.send_text(
                                json.dumps(
                                    {
                                        "type": "interrupt",
                                        "tool": action["name"],
                                        "args": action["args"],
                                    }
                                )
                            )
                            continue

                        # Collect candidate message lists from any part of the chunk.
                        candidate_lists: list = []

                        if isinstance(chunk, dict):
                            # stream_mode="updates" yields {node_name: state_update}.
                            for node_update in chunk.values():
                                if isinstance(node_update, dict):
                                    msgs = node_update.get("messages")
                                    if isinstance(msgs, list):
                                        candidate_lists.append(msgs)
                                elif isinstance(node_update, list):
                                    candidate_lists.append(node_update)
                            # Also check the chunk itself for a "messages" key.
                            if isinstance(chunk.get("messages"), list):
                                candidate_lists.append(chunk["messages"])
                        elif isinstance(chunk, list):
                            candidate_lists.append(chunk)

                        sent_any = False
                        for messages in candidate_lists:
                            for msg in messages:
                                # Normalize message to (role, content) regardless of
                                # whether it is an object (AIMessage/ToolMessage) or a dict.
                                msg_type = None
                                content = None
                                if isinstance(msg, dict):
                                    msg_type = msg.get("type") or msg.get("role")
                                    content = msg.get("content")
                                else:
                                    msg_type = getattr(msg, "type", None) or getattr(
                                        msg, "role", None
                                    )
                                    content = getattr(msg, "content", None)

                                # Only render assistant/AI text content.
                                if msg_type not in ("ai", "assistant"):
                                    continue
                                if content is None:
                                    continue
                                # Normalize Gemini-style list content to a string.
                                if isinstance(content, list):
                                    text_parts = []
                                    for block in content:
                                        if isinstance(block, dict):
                                            text_parts.append(block.get("text", ""))
                                        elif isinstance(block, str):
                                            text_parts.append(block)
                                    text_to_send = "".join(text_parts)
                                elif isinstance(content, str):
                                    text_to_send = content
                                else:
                                    text_to_send = str(content)
                                if not text_to_send:
                                    continue
                                await websocket.send_text(
                                    json.dumps(
                                        {
                                            "type": "message",
                                            "content": text_to_send,
                                        }
                                    )
                                )
                                sent_any = True

                        if not sent_any and chunk_count <= 3:
                            print(
                                f"[WebSocket] chunk {chunk_count}: no AI text message extracted"
                            )

                    print(
                        f"[WebSocket] Stream completed for thread {thread_id}: "
                        f"{chunk_count} chunks"
                    )

                await asyncio.wait_for(_stream(), timeout=120.0)

            except asyncio.TimeoutError:
                err_msg = "\n[Error: Request timed out. The model may be slow or overloaded. Please try again.]"
                try:
                    await websocket.send_text(err_msg)
                except Exception:
                    pass
                print(f"[WebSocket] Stream timed out for thread {thread_id}")
                continue  # keep the WebSocket open for the next message
            except Exception as exc:
                # Tell the client what happened instead of dropping silently.
                err_msg = f"\n[Error: {exc}]"
                try:
                    await websocket.send_text(err_msg)
                except Exception:
                    pass
                print(f"WebSocket stream error for thread {thread_id}: {exc}")
                break  # exit the message loop after a stream error

    except WebSocketDisconnect:
        print("Client has closed the connection")
    except Exception as exc:
        print(f"WebSocket error: {exc}")
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
