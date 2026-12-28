"""Streaming vs non-streaming.
python streaming.py               timing comparison
python streaming.py --interrupt   simulate a broken stream
python streaming.py --type        typing effect (slower, so ignore the total time)
"""
import itertools
import os
import sys
import threading
import time

from anthropic import Anthropic
from openai import OpenAI
from openai.lib.streaming.chat import ChatCompletionStreamState

from llm_calls import CLAUDE_MODEL, OPENAI_MODEL  # llm_calls also loads .env

PROMPT = "Explain how the internet works in about 200 words."
TYPING = "--type" in sys.argv
INTERRUPT = "--interrupt" in sys.argv


class Spinner:
    """Spins until stop() is called."""

    def __init__(self):
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.spin, daemon=True)
        self.thread.start()

    def spin(self):
        for mark in itertools.cycle("|/-\\"):
            if self.done.is_set():
                break
            print(f"\r{mark} waiting...", end="", flush=True)
            self.done.wait(0.1)

    def stop(self):
        if not self.done.is_set():
            self.done.set()
            self.thread.join()
            print("\r" + " " * 20 + "\r", end="", flush=True)


def emit(text):
    if not TYPING:
        print(text, end="", flush=True)
        return
    for char in text:
        print(char, end="", flush=True)
        time.sleep(0.01)


def consume(pieces, start, spinner):
    """Print chunks as they arrive. Returns (text, first_token_time, error)."""
    parts, first, error = [], None, None
    try:
        for number, piece in enumerate(pieces):
            if INTERRUPT and number == 1:
                raise ConnectionError("simulated interruption")
            if first is None:
                first = time.perf_counter() - start
                spinner.stop()
            parts.append(piece)
            emit(piece)
    except (Exception, KeyboardInterrupt) as exc:  # keep what has arrived
        error = type(exc).__name__
    spinner.stop()
    return "".join(parts), first, error


def openai_args():
    args = {"model": OPENAI_MODEL, "messages": [{"role": "user", "content": PROMPT}]}
    if os.getenv("OPENAI_BASE_URL"):
        args["max_tokens"] = 1000
    else:
        args.update(max_completion_tokens=1000, reasoning_effort="none")
    return args


def openai_plain():
    response = OpenAI().chat.completions.create(**openai_args())
    return response.choices[0].message.content


def openai_stream():
    start, spinner = time.perf_counter(), Spinner()
    state = ChatCompletionStreamState()  # the SDK rebuilds the message from the chunks

    def pieces():
        for chunk in OpenAI().chat.completions.create(**openai_args(), stream=True):
            state.handle_chunk(chunk)
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    text, first, error = consume(pieces(), start, spinner)
    total = time.perf_counter() - start
    matches = None
    if not error:
        matches = text == state.get_final_completion().choices[0].message.content
    return text, first, total, error, matches


def claude_args():
    return {"model": CLAUDE_MODEL, "max_tokens": 1000,
            "messages": [{"role": "user", "content": PROMPT}]}


def claude_plain():
    response = Anthropic().messages.create(**claude_args())
    return "".join(b.text for b in response.content if b.type == "text")


def claude_stream():
    start, spinner = time.perf_counter(), Spinner()
    result = {}

    def pieces():
        with Anthropic().messages.stream(**claude_args()) as stream:
            yield from stream.text_stream
            result["final"] = stream.get_final_message()

    text, first, error = consume(pieces(), start, spinner)
    total = time.perf_counter() - start
    matches = None
    if not error:
        final = result["final"]
        matches = text == "".join(b.text for b in final.content if b.type == "text")
    return text, first, total, error, matches


def compare(name, key_name, plain, stream):
    print(f"\n===== {name} =====")
    if not os.getenv(key_name):
        print(f"Skipped: {key_name} is not set in .env")
        return
    try:
        plain_time = None
        if not INTERRUPT:
            start, spinner = time.perf_counter(), Spinner()
            try:
                answer = plain()
            finally:
                spinner.stop()
            plain_time = time.perf_counter() - start
            print(f"[non-streaming]\n{answer}\n")

        print("[streaming]")
        text, first, total, error, matches = stream()
    except Exception as exc:
        print(f"Request failed: {type(exc).__name__}")
        return

    print()
    if error:
        print(f"\nStream interrupted ({error}). Kept {len(text)} characters:\n{text}")
        return
    if first is None:
        print("No text was received.")
        return
    print(f"\nCollected text matches final message: {'Yes' if matches else 'No'}")
    if plain_time is not None:
        print(f"Non-streaming: first output after {plain_time:.1f} s | "
              f"Streaming: first token after {first:.1f} s")
        print(f"Total time: non-streaming {plain_time:.1f} s | streaming {total:.1f} s")


if __name__ == "__main__":
    compare("OpenAI", "OPENAI_API_KEY", openai_plain, openai_stream)
    compare("Claude", "ANTHROPIC_API_KEY", claude_plain, claude_stream)
