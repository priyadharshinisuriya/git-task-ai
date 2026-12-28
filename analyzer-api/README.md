# AI Resume Analyzer

## Purpose
A FastAPI service that compares a resume with a job description and returns a score, matched and missing skills, and a short reason. It is a learning project to support a human reviewer, not to make hiring decisions.

## Architecture
```mermaid
flowchart LR
  A[Client] -->|file or text + job| B[FastAPI]
  B --> C[Check type, size, token limit]
  C --> D[Extract text: PDF, DOCX, TXT]
  D --> E[LLM with timeout and retry]
  E --> F[Validate JSON with Pydantic]
  F --> G[Result, token usage, cost]
```

| File | Role |
|---|---|
| main.py | API, validation, LLM call, logging |
| test_api.py | pytest tests with a mocked LLM |
| evaluate.py, golden_set.json | skill extraction evaluation |
| fake_llm.py | forces failures for manual tests |

## Setup (Windows PowerShell)
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env

Put your API key in `.env`. Never commit that file.

## .env.example
| Variable | Meaning |
|---|---|
| LLM_API_KEY | your key (secret) |
| LLM_MODEL | model name |
| LLM_BASE_URL | OpenAI-compatible endpoint; empty for OpenAI |
| INPUT_PRICE_PER_1M, OUTPUT_PRICE_PER_1M | used for the cost estimate |
| LLM_TIMEOUT | seconds per LLM attempt |
| MAX_RESUME_TOKENS | estimated resume limit |

## Run
    uvicorn main:app --reload

Interactive docs: http://127.0.0.1:8000/docs

## Example curl
    curl.exe http://127.0.0.1:8000/health
    curl.exe -X POST http://127.0.0.1:8000/analyze -F "job_description=Data engineer: Python, SQL, Docker" -F "resume_file=@sample_resume.txt"
    curl.exe -X POST http://127.0.0.1:8000/analyze-batch -F "job_description=Data engineer: Python, SQL" -F "resume_files=@sample_resume.txt" -F "resume_files=@sample_resume.txt"

## Errors
| Code | Meaning |
|---|---|
| 400 | missing or empty input, or both file and text |
| 413 | file, text or batch too large |
| 415 | not PDF, DOCX or TXT |
| 422 | unreadable file or no text |
| 502 | invalid or rejected LLM reply |
| 503 | LLM timeout, rate limit or outage |

## Tests and evaluation
    python -m pytest --cov=main --cov-report=term-missing
    python evaluate.py v2

| Metric | v1 | v2 |
|---|---|---|
| Precision | 0.82 | 0.96 |
| Recall | 0.85 | 0.94 |
| Accuracy | 0.72 | 0.91 |
| Avg score difference (2 runs) | 0.00 | 1.88 |

Measured with gemini-3.5-flash-lite on 2026-12-28. The v2 rules are now part of main.py.

## Limitations
- The score is the model's judgement. It can be wrong and can change between runs.
- The evaluation uses only 8 made-up resumes, and the prompt was tuned on them. It measures skill extraction, not whether the score is right.
- Scanned (image) PDFs are not supported.
- The token limit is an estimate (about 4 characters per token).
- There is no authentication or per-user rate limit.

## Fairness and privacy
- The full resume, including name and any personal details, is sent to the LLM provider.
- Bias has **not** been tested. The model may be influenced by names, gender, age, college or writing style.
- A person must make every hiring decision. Do not reject anyone on the score alone.
- Use sample data with a free-tier key, because prompts may be used to improve the provider's products.
