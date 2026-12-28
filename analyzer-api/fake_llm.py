"""Fake LLM used only to force failures. Run: uvicorn fake_llm:app --port 9000"""
import asyncio

from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()


@app.post("/{mode}/chat/completions")
async def chat(mode: str):
    if mode == "ratelimit":
        return JSONResponse({"error": {"message": "rate limited"}}, status_code=429)
    if mode == "slow":
        await asyncio.sleep(10)
    return {"id": "x", "object": "chat.completion", "created": 0, "model": "fake",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": "this is not JSON"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
