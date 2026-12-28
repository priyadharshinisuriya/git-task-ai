"""POST /chat/stream with Server-Sent Events. Run: uvicorn chat_stream:app"""
import asyncio
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

load_dotenv()
logger = logging.getLogger("uvicorn.error")
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
app = FastAPI(title="Streaming chat")


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000,
                        examples=["Explain how the internet works in 300 words."])


def sse(data: str) -> str:
    """One Server-Sent Event: a data line followed by a blank line."""
    return f"data: {data}\n\n"


async def event_stream(prompt: str):
    args = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "stream": True}
    if os.getenv("OPENAI_BASE_URL"):
        args["max_tokens"] = 1000
    else:
        args.update(max_completion_tokens=1000, reasoning_effort="none")
    try:
        # "async with" closes the connections even if the client leaves early
        async with AsyncOpenAI(timeout=60) as client:
            async with await client.chat.completions.create(**args) as stream:
                async for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        # JSON keeps newlines inside the text from breaking the event
                        yield sse(json.dumps({"text": chunk.choices[0].delta.content}))
    except asyncio.CancelledError:
        logger.info("Client disconnected, stream stopped")
        raise
    except Exception as exc:
        logger.error("LLM stream failed: %s", type(exc).__name__)
        yield sse(json.dumps({"error": "The AI service failed. Please try again."}))
    yield sse("[DONE]")


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(500, "Server is not configured.")
    return StreamingResponse(event_stream(request.prompt), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(Path(__file__).with_name("index.html"))
