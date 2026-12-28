# Task 2: Failure case tests

| Failure case | Status code | Message |
|---|---|---|
| LLM timeout (3 attempts) | 503 | The AI service took too long. Please try again. |
| LLM rate limit (3 attempts) | 503 | The AI service is busy. Please try again in a minute. |
| LLM returns invalid JSON (3 attempts) | 502 | The AI service returned an invalid reply. Please try again. |
| Resume over the token limit | 413 | Resume too long: about 3250 tokens, limit is 3000. |
| Unsupported file type | 415 | Unsupported file type. Upload a PDF, DOCX or TXT file. |

## How to run (PowerShell, inside analyzer-api with .venv active)

Terminal 1, the fake LLM:

    uvicorn fake_llm:app --port 9000

Terminal 2, the API. Stop it with Ctrl+C before changing the mode:

    $env:LLM_TIMEOUT="2"
    $env:LLM_BASE_URL="http://127.0.0.1:9000/slow/"       # case 1
    uvicorn main:app
    # case 2: .../ratelimit/    case 3: .../badjson/

Terminal 3, the requests:

    curl.exe -i -X POST http://127.0.0.1:8000/analyze -F "job_description=Python" -F "resume_text=Python"

    # case 4
    "x" * 13000 | Set-Content long.txt
    curl.exe -i -X POST http://127.0.0.1:8000/analyze -F "job_description=Python" -F "resume_file=@long.txt"

    # case 5
    "x" | Set-Content photo.png
    curl.exe -i -X POST http://127.0.0.1:8000/analyze -F "job_description=Python" -F "resume_file=@photo.png"

Afterwards close Terminal 2 so the test settings are cleared, and delete long.txt and photo.png.
