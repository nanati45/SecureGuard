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
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from celery_app import process_pull_request

app = FastAPI()

@app.post("/api/webhook")
async def github_webhook(request: Request):
    event = request.headers.get("X-GitHub-Event")
    if event != "pull_request":
        return {"status": "ignored", "reason": f"event '{event}' is not pull_request"}

    payload = await request.json()
    action = payload.get("action")

    if action not in ("opened", "synchronize"):
        return {"status": "ignored", "reason": f"action '{action}' is not handled"}

    pr = payload.get("pull_request", {})
    repo = payload.get("repository", {})

    task_payload = {
        "action": action,
        "pr_number": pr.get("number"),
        "pr_url": pr.get("html_url"),
        "diff_url": pr.get("diff_url"),
        "repo_full_name": repo.get("full_name"),
        "repo_clone_url": repo.get("clone_url"),
        "head_sha": pr.get("head", {}).get("sha"),
    }

    # Queue the job in Redis and do NOT wait for it to finish
    task = process_pull_request.delay(task_payload)

    return JSONResponse(
        status_code=200,
        content={
            "status": "queued",
            "task_id": task.id,
            "pr_url": task_payload["pr_url"],
        },
    )