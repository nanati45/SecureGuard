import os
from celery import Celery
from dotenv import load_dotenv

from backend.services.diff_fetcher import fetch_pr_diff

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "secureguard",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

@celery_app.task(name="tasks.process_pull_request")
def process_pull_request(repo_full_name: str, pr_number: int) -> dict:
    diff_text = fetch_pr_diff(repo_full_name, pr_number)
    added_lines = [
        line[1:]
        for line in diff_text.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]

    print(
        f"[WORKER] Fetched diff for {repo_full_name}#{pr_number}: "
        f"{len(diff_text)} chars, {len(added_lines)} added lines"
    )

    # Next step: pass `diff_text` and `added_lines` into your rules.json / LLM auditor
    return {
        "repo": repo_full_name,
        "pr_number": pr_number,
        "diff_length": len(diff_text),
        "added_lines_count": len(added_lines),
    }