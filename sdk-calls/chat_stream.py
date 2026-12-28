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

import usage_tracker as usage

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


async def event_stream(messages: list[dict], estimated: int, call_id: int):
    args = {"model": MODEL, "messages": messages, "stream": True,
            "stream_options": {"include_usage": True}}  # ask for usage in the stream
    if os.getenv("OPENAI_BASE_URL"):
        args["max_tokens"] = usage.CONFIG["max_output_tokens"]
    else:
        args.update(max_completion_tokens=usage.CONFIG["max_output_tokens"],
                    reasoning_effort="none")
    actual, text, status, started = None, "", "interrupted", False

    def save():
        """Log real usage if the API sent it, otherwise fall back to estimates."""
        if actual:
            input_tokens = actual.prompt_tokens
            # Some services leave thinking tokens out of completion_tokens
            output_tokens = max(actual.completion_tokens or 0,
                                (actual.total_tokens or 0) - input_tokens)
        elif started:
            input_tokens, output_tokens = estimated, usage.count_text(text)
        else:
            input_tokens, output_tokens = 0, 0
        return usage.record(call_id, MODEL, input_tokens, output_tokens, status)

    try:
        # "async with" closes the connections even if the client leaves early
        async with AsyncOpenAI(timeout=60) as client:
            async with await client.chat.completions.create(**args) as stream:
                started = True
                async for chunk in stream:
                    if chunk.usage:
                        actual = chunk.usage
                    if chunk.choices and chunk.choices[0].finish_reason:
                        logger.info("Finish reason: %s", chunk.choices[0].finish_reason)
                    if chunk.choices and chunk.choices[0].delta.content:
                        piece = chunk.choices[0].delta.content
                        text += piece
                        # JSON keeps newlines inside the text from breaking the event
                        yield sse(json.dumps({"text": piece}))
        status = "ok" if actual else "no_usage"
    except asyncio.CancelledError:
        logger.info("Client disconnected, stream stopped")
        raise
    except Exception as exc:
        status = "error"
        logger.error("LLM stream failed: %s", type(exc).__name__)
        yield sse(json.dumps({"error": "The AI service failed. Please try again."}))
    finally:
        cost = save()  # runs on success, failure and disconnect
        actual_text = actual.prompt_tokens if actual else "n/a"
        summary = (f"Estimated input tokens: {estimated} | Actual: {actual_text} "
                   f"| Cost: ${cost:.6f}")
        logger.info(summary)
    yield sse(json.dumps({"usage": summary}))
    yield sse("[DONE]")


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(500, "Server is not configured.")
    if MODEL not in usage.CONFIG["models"]:
        raise HTTPException(500, f"Add prices for {MODEL} to config.json.")
    messages = [{"role": "user", "content": request.prompt}]
    try:
        estimated = usage.count_tokens(messages, MODEL)
        call_id = usage.reserve(MODEL, estimated)
    except usage.ContextLimitExceeded as exc:
        raise HTTPException(413, str(exc))
    except usage.BudgetExceeded as exc:
        raise HTTPException(429, str(exc))
    return StreamingResponse(event_stream(messages, estimated, call_id),
                             media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/usage")
def get_usage():
    return usage.today_usage()


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(Path(__file__).with_name("index.html"))
