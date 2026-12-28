"""Run the golden set twice against the real LLM.  Usage: python evaluate.py v1   or   v2"""
import asyncio
import json
import os
import sys

from fastapi import HTTPException

import main

RULES_V2 = """
Rules for extracted_skills:
- Include only technical skills the candidate has used or claims to have.
- Leave out skills they want to learn or say they lack, and soft skills.
- Use full standard names, e.g. PostgreSQL, scikit-learn, JavaScript, REST API.
- Do not add skills that are only implied by another skill."""

JOB = "Data engineer: Python, SQL, Git, pandas, Airflow, Docker, AWS."
DELAY = float(os.getenv("EVAL_DELAY", "6"))  # pause between calls for free-tier limits


async def run(golden):
    results = []
    for person in golden:
        try:
            analysis, _ = await main.call_llm(person["resume"], JOB)
        except HTTPException as exc:
            sys.exit(f"Stopped at {person['name']}: {exc.detail} Try again later.")
        results.append(analysis)
        print(f"  {person['name']} done")
        await asyncio.sleep(DELAY)
    return results


async def evaluate(version):
    if version == "v2":
        main.SYSTEM_PROMPT += RULES_V2
    with open("golden_set.json") as f:
        golden = json.load(f)
    runs = [await run(golden), await run(golden)]

    tp = fp = fn = 0
    mistakes = []
    for number, results in enumerate(runs, 1):
        for person, analysis in zip(golden, results):
            expected = set(person["skills"])
            found = {s.strip().lower() for s in analysis.extracted_skills}
            tp += len(expected & found)
            fp += len(found - expected)
            fn += len(expected - found)
            if expected != found:
                mistakes.append(f"- Run {number}, {person['name']}: missed {sorted(expected - found)}, "
                                f"extra {sorted(found - expected)}")

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    accuracy = tp / (tp + fp + fn) if tp + fp + fn else 0
    diff = sum(abs(a.score - b.score) for a, b in zip(*runs)) / len(golden)
    report = "\n".join([
        f"# Evaluation, prompt {version} ({main.MODEL})",
        f"- Precision: {precision:.2f}",
        f"- Recall: {recall:.2f}",
        f"- Accuracy, correct / (correct + missed + extra): {accuracy:.2f}",
        f"- Average score difference between 2 runs: {diff:.2f}",
        "", "## Mistakes", *(mistakes or ["None"])])
    with open(f"EVALUATION_{version}.md", "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    if version not in ("v1", "v2"):
        sys.exit("Use v1 or v2")
    asyncio.run(evaluate(version))
