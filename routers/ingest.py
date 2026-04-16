import json
import uuid
from fastapi import APIRouter, HTTPException
from models.schemas import IngestRequest
from agents.router import route_request
from agents.einvois import process_einvois
from agents.hr import process_hr
from utils.logger import log_event

router = APIRouter()

# In-memory mock state for HITL validation
PENDING_TASKS = {}

@router.post("/ingest")
def ingest_data(request: IngestRequest):
    log_event("api_ingest", {"message": request.message, "context": request.context})

    # 1. Routing
    route = route_request(request.message)

    # 2. Execution
    task_id = str(uuid.uuid4())
    result = None

    if route == "einvois":
        result_str = process_einvois(request.message)
        try:
            result = json.loads(result_str)
        except:
            result = {"raw_output": result_str}
    elif route == "hr":
        result_str = process_hr(request.message)
        try:
            result = json.loads(result_str)
        except:
            result = {"raw_output": result_str}
    else:
        raise HTTPException(status_code=400, detail="Could not determine routing intent.")

    # 3. Store in pending state (HITL Mock)
    PENDING_TASKS[task_id] = {
        "route": route,
        "payload": result,
        "status": "pending_approval"
    }

    log_event("task_created", {"task_id": task_id, "route": route, "status": "pending_approval"})

    return {
        "status": "success",
        "task_id": task_id,
        "route": route,
        "message": "Task queued for approval.",
        "preview": result
    }
