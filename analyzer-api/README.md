# Resume Analyzer API

## Run (PowerShell)
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env    # then put your key in .env
    uvicorn main:app --reload

Open http://127.0.0.1:8000/docs

## Test
    curl.exe -X POST http://127.0.0.1:8000/analyze -F "resume_file=@resume.pdf" -F "job_description=Python developer with SQL and Docker"
    curl.exe http://127.0.0.1:8000/health

## Errors
| Code | Meaning |
|---|---|
| 400 | Missing or empty input, or both file and text sent |
| 413 | File over 2 MB or text over 20,000 characters |
| 415 | Not PDF, DOCX or TXT |
| 422 | Unreadable file, no text, or missing field |
| 502 | LLM call failed |

## Error handling
- LLM calls time out after `LLM_TIMEOUT` seconds and are tried up to 3 times.
- 503: timeout, rate limit or outage. 502: invalid or rejected reply.
- Resumes over `MAX_RESUME_TOKENS` (estimated) get 413.
- Each response has an `X-Request-ID` header that matches the logs.
- `POST /analyze-batch` takes up to 10 files, 3 LLM calls at a time, with a status per file.

See ERROR_TESTS.md for the failure tests.
