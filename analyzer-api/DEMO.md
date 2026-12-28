# 5-minute demo

**Before:** start the server, open /docs, close .env, run one practice request.

1. **0:00 Purpose (30s).** "It compares a resume with a job and helps a reviewer. It does not decide."
2. **0:30 Architecture (45s).** Show the diagram in the README.
3. **1:15 Upload (1 min).** POST /analyze, upload sample_resume.txt. Job: `Data engineer: Python, SQL, pandas, Airflow, Docker, AWS.` Clear the word "string" from resume_text.
4. **2:15 Output (1.5 min).** Show score, matched and missing skills, reasoning, token usage and cost. Check one skill against the resume aloud.
5. **3:45 Failure (45s).** Upload any image and show 415 with its clear message.
6. **4:30 Limits (30s).** Small test set, bias not tested, human decides.

## Can it be wrong?
Yes. On my 8 test resumes, skill precision was 0.96 and recall 0.94, so it still missed or added some skills. The score changed by 1.88 points on average between two runs, and I have not measured whether the score itself is correct. So a person should check the result against the resume.

## How do you stop bias?
I cannot say I have stopped it. I have not tested for bias, and the name is sent to the model. Next steps would be to remove name, gender, age and photo details before the call, run the same resume with different names and compare scores, score against job skills only, and keep a human making the decision.
