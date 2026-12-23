"""Score the agent on 30 questions about the demo database.

    python -m evaluation.run --check   verify the reference SQL, no model used
    python -m evaluation.run           run every question and score it
"""

import argparse
import asyncio
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import httpx

from backend.agent.service import run_agent
from backend.providers.adapters.freellmapi import freellmapi_base_url
from backend.providers.config import get_provider_config
from backend.schema.service import load_schema
from backend.sql.executor import execute_sql
from backend.sql.validator import build_allowed_tables, validate_query
from evaluation.scoring import percentile, rows_match


FOLDER = Path(__file__).parent


def load_questions() -> list[dict]:

    return json.loads(
        (FOLDER / "questions.json").read_text(encoding="utf-8")
    )


def reference_answers(questions: list[dict]) -> dict[int, list[dict]]:
    """Run the reference SQL through the same validator the agent uses."""

    allowed = build_allowed_tables(load_schema())
    items = [item for item in questions if item["sql"]]

    def answer(item):
        statement = validate_query(item["sql"], allowed)
        return execute_sql(statement.sql(dialect="postgres"))["rows"]

    # Every query opens its own connection, which is slow on a remote server.
    with ThreadPoolExecutor(max_workers=6) as pool:
        return dict(
            zip((item["id"] for item in items), pool.map(answer, items))
        )


def judge(item: dict, state: dict, answers: dict) -> str:
    """Return correct, wrong, failed, invalid_output or provider_error."""

    error = state.get("error") or ""
    execution = state.get("execution")

    if error.startswith("Model request failed"):
        return "provider_error"

    # Messages raised by backend/sql/parser.py
    if error.startswith("LLM re") or error == "Generated SQL is empty":
        return "invalid_output"

    if item["sql"] is None:
        # Right only if the model declined or the validator blocked it.
        return "wrong" if execution else "correct"

    if execution is None:
        return "failed"

    matched = rows_match(
        answers[item["id"]],
        execution.rows,
        item["ordered"]
    )

    return "correct" if matched else "wrong"


async def evaluate(item: dict, answers: dict, limit) -> dict:

    async with limit:

        started = time.perf_counter()

        state = await run_agent(item["question"])

        seconds = time.perf_counter() - started

    generation = state.get("generation")

    result = {
        "id": item["id"],
        "difficulty": item["difficulty"],
        "question": item["question"],
        "verdict": judge(item, state, answers),
        "seconds": round(seconds, 2),
        # The rest is mostly database round trips from this machine.
        "model_seconds": (
            round(generation.model_ms / 1000, 2) if generation else None
        ),
        "corrections": state.get("retry_count", 0),
        "model": generation.model if generation else None,
        "sql": state.get("sql"),
        "error": state.get("error")
    }

    print(
        f"{result['id']:>2}  {result['verdict']:<15}"
        f"{result['seconds']:>6.1f}s  {result['question'][:70]}",
        flush=True
    )

    return result


def summarize(results: list[dict]) -> dict:

    verdicts = Counter(r["verdict"] for r in results)
    total = len(results)

    model_seconds = [
        r["model_seconds"] for r in results
        if r["model_seconds"] is not None
    ]

    replied = [r for r in results if r["verdict"] != "provider_error"]
    answerable = [r for r in results if r["difficulty"] != "refuse"]

    def percent(part, whole):
        return round(100 * part / whole, 1) if whole else None

    return {
        "questions": total,
        "verdicts": dict(verdicts),
        "correct_percent": percent(verdicts["correct"], total),
        "completed_percent": percent(
            sum(r["verdict"] in ("correct", "wrong") for r in answerable),
            len(answerable)
        ),
        "valid_output_percent": percent(
            len(replied) - verdicts["invalid_output"],
            len(replied)
        ),
        "p50_seconds": (
            percentile([r["seconds"] for r in replied], 50)
            if replied else None
        ),
        "p95_seconds": (
            percentile([r["seconds"] for r in replied], 95)
            if replied else None
        ),
        "p95_model_seconds": (
            percentile(model_seconds, 95) if model_seconds else None
        ),
        "models": dict(Counter(r["model"] for r in results if r["model"]))
    }


def check_router(api_key: str) -> None:
    """Fail early with a useful message instead of 30 provider errors."""

    url = freellmapi_base_url()

    try:
        status = httpx.get(
            f"{url}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10
        ).status_code
    except httpx.TransportError:
        sys.exit(f"FreeLLMAPI is not running at {url}")

    if status != 200:
        sys.exit(f"FreeLLMAPI at {url} returned HTTP {status}. Check the key.")


async def run_all(questions, answers, concurrency) -> list[dict]:

    limit = asyncio.Semaphore(concurrency)

    return await asyncio.gather(
        *(evaluate(item, answers, limit) for item in questions)
    )


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--provider", default="freellmapi")
    parser.add_argument("--concurrency", type=int, default=4)
    args = parser.parse_args()

    questions = load_questions()

    if args.check:
        for number, rows in reference_answers(questions).items():
            print(number, [[str(v) for v in r.values()] for r in rows])
        return

    os.environ["LLM_PROVIDER"] = args.provider

    try:
        config = get_provider_config()
    except ValueError as exc:
        sys.exit(f"{exc} in .env")

    if config.kind == "freellmapi":
        check_router(config.api_key)

    results = asyncio.run(
        run_all(questions, reference_answers(questions), args.concurrency)
    )
    summary = summarize(results)

    now = datetime.now(timezone.utc)
    folder = FOLDER / "results"
    folder.mkdir(exist_ok=True)
    path = folder / f"{now:%Y%m%d-%H%M%S}.json"
    path.write_text(
        json.dumps(
            {
                "run_at": now.isoformat(),
                "provider": config.kind,
                "requested_model": config.model,
                "concurrency": args.concurrency,
                "summary": summary,
                "results": results
            },
            indent=2
        ),
        encoding="utf-8"
    )

    print(json.dumps(summary, indent=2))
    print(f"Saved to {path}")


if __name__ == "__main__":
    main()
