"""API tests with a mocked LLM. No key or internet is needed."""
import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APITimeoutError

import main

client = TestClient(main.app)
GOOD = json.dumps({"candidate_name": "Asha", "score": 80, "matched_skills": ["Python"],
                   "missing_skills": ["Docker"], "reasoning": "Good fit.",
                   "extracted_skills": ["Python"]})
JOB = {"job_description": "Python developer"}


@pytest.fixture
def llm(monkeypatch):
    """Put replies (text or exceptions) in the list; the fake returns them in order."""
    replies, calls = [], []

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=self)

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def create(self, **kwargs):
            calls.append(kwargs)
            reply = replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=reply))],
                usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15))

    async def no_wait(seconds):
        pass

    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setattr(main, "AsyncOpenAI", FakeClient)
    monkeypatch.setattr(main.asyncio, "sleep", no_wait)
    return SimpleNamespace(replies=replies, calls=calls)


def post(data=None, files=None):
    return client.post("/analyze", data={**JOB, **(data or {})}, files=files)


def test_success(llm):
    llm.replies.append(GOOD)
    r = post({"resume_text": "Python"})
    assert r.status_code == 200
    assert r.json()["score"] == 80
    assert r.json()["token_usage"]["total_tokens"] == 15


def test_invalid_json_then_success(llm):
    llm.replies.extend(["not json", GOOD])
    r = post({"resume_text": "Python"})
    assert r.status_code == 200
    assert len(llm.calls) == 2
    assert r.json()["token_usage"]["total_tokens"] == 30


def test_empty_file(llm):
    r = post(files={"resume_file": ("a.txt", b"")})
    assert r.status_code == 400
    assert not llm.calls


def test_wrong_type(llm):
    r = post(files={"resume_file": ("a.png", b"x")})
    assert r.status_code == 415
    assert not llm.calls


def test_timeout_gives_503(llm):
    error = APITimeoutError(request=httpx.Request("POST", "http://test"))
    llm.replies.extend([error] * 3)
    assert post({"resume_text": "Python"}).status_code == 503
    assert len(llm.calls) == 3


def test_resume_too_long(llm):
    assert post({"resume_text": "x" * 13000}).status_code == 413


def test_batch(llm):
    llm.replies.append(GOOD)
    r = client.post("/analyze-batch", data=JOB, files=[
        ("resume_files", ("a.txt", b"Python")), ("resume_files", ("b.png", b"x"))])
    assert [x["status"] for x in r.json()["results"]] == [200, 415]


def test_health():
    assert client.get("/health").json() == {"status": "ok"}
