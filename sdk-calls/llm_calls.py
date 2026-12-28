"""Ask OpenAI and Claude the same questions. Run: python llm_calls.py"""
import os

from anthropic import Anthropic, AnthropicError
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()

OPENAI_MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL") or "claude-haiku-5-5"
SYSTEM = "You are a helpful tutor. Answer in at most 3 sentences."
QUESTIONS = [
    "What is an API?",
    "Explain the difference between a list and a tuple in Python.",
    "What is a token in a large language model?",
]


def ask_openai(prompt, temperature=0.7, max_tokens=1000):
    client = OpenAI()  # reads OPENAI_API_KEY (and OPENAI_BASE_URL if set)
    if os.getenv("OPENAI_BASE_URL"):  # another OpenAI-compatible service
        extra = {"max_tokens": max_tokens}
    else:  # current OpenAI models use max_completion_tokens instead of max_tokens
        extra = {"max_completion_tokens": max_tokens, "reasoning_effort": "none"}
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": prompt}],
        temperature=temperature,
        **extra,
    )
    usage = response.usage
    return {
        "answer": response.choices[0].message.content,
        "model": response.model,
        "input": usage.prompt_tokens,
        "output": usage.completion_tokens,
        "total": usage.total_tokens,
    }


def ask_claude(prompt, system, max_tokens=1000):
    client = Anthropic()  # reads ANTHROPIC_API_KEY
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,  # required
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    usage = response.usage
    return {
        # content is a list of blocks; keep only the text ones
        "answer": "".join(b.text for b in response.content if b.type == "text"),
        "model": response.model,
        "input": usage.input_tokens,
        "output": usage.output_tokens,
        "total": usage.input_tokens + usage.output_tokens,  # not returned by the API
    }


def show(name, key_name, ask):
    print(f"\n--- {name} ---")
    if not os.getenv(key_name):
        print(f"Skipped: {key_name} is not set in .env")
        return
    try:
        result = ask()
    except (OpenAIError, AnthropicError) as exc:
        print(f"Request failed: {type(exc).__name__}")
        return
    print("Model :", result["model"])
    print("Answer:", result["answer"])
    print(f"Tokens: input={result['input']} output={result['output']} total={result['total']}")


def main():
    for number, question in enumerate(QUESTIONS, 1):
        print(f"\n===== Question {number}: {question}")
        show("OpenAI", "OPENAI_API_KEY", lambda: ask_openai(question))
        show("Claude", "ANTHROPIC_API_KEY", lambda: ask_claude(question, SYSTEM))


if __name__ == "__main__":
    main()
