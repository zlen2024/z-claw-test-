from fastapi import APIRouter, HTTPException
from models.schemas import ApprovalRequest
from utils.logger import log_event
from routers.ingest import PENDING_TASKS

router = APIRouter()

@router.post("/approve")
def approve_task(request: ApprovalRequest):
    task_id = request.task_id

    if task_id not in PENDING_TASKS:
        raise HTTPException(status_code=404, detail="Task not found or already processed.")

    task = PENDING_TASKS[task_id]

    if task["status"] != "pending_approval":
        raise HTTPException(status_code=400, detail="Task is not in a pending state.")

    if request.approved:
        # Simulate final submission
        task["status"] = "approved_and_submitted"
        log_event("task_approved", {"task_id": task_id, "comments": request.comments, "payload": task["payload"]})
        message = "Task approved and submitted successfully."
    else:
        task["status"] = "rejected"
        log_event("task_rejected", {"task_id": task_id, "comments": request.comments})
        message = "Task rejected."

    # Optional: cleanup memory
    # del PENDING_TASKS[task_id]

    return {
        "status": task["status"],
        "task_id": task_id,
        "message": message
    }
