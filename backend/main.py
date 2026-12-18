import os

from celery import Celery
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow requests from Next.js running on port 3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "secureguard",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

@celery_app.task(name="tasks.process_pull_request")
def process_pull_request(pr_data: dict):
    repo_name = pr_data.get("repo_full_name")
    pr_number = pr_data.get("pr_number")
    pr_url = pr_data.get("pr_url")
    action = pr_data.get("action")

    print(f"[WORKER] Starting scan for {repo_name} PR #{pr_number} ({action})")
    print(f"[WORKER] PR URL: {pr_url}")

    # Put your heavy scan logic here (fetching diff, running static analysis, etc.)

    return {"status": "completed", "repo": repo_name, "pr_number": pr_number}