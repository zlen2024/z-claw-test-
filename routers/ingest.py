import json
import uuid
import re
import os
from typing import Dict
from fastapi import APIRouter, HTTPException
from models.schemas import IngestRequest
from agents.router import route_request
from agents.einvois import process_einvois
from agents.hr import process_hr
from utils.logger import log_event

router = APIRouter()

# In-memory mock state for HITL validation
PENDING_TASKS = {}

def sanitize_pii(text: str) -> str:
    # Use regex to match NRIC: followed by numbers and hyphens
    return re.sub(r"NRIC:\s*[\d\-]+", "NRIC: {{NRIC_TOKEN}}", text)

def rehydrate_pii(text: str, token_map: Dict[str, str]) -> str:
    for token, value in token_map.items():
         text = text.replace(f"{{{{{token}}}}}", value)
    return text

def extract_pii(text: str) -> Dict[str, str]:
    match = re.search(r"NRIC:\s*([\d\-]+)", text)
    if match:
        return {"NRIC_TOKEN": match.group(1)}
    return {}

@router.post("/ingest")
def ingest_data(request: IngestRequest):
    log_event("api_ingest", {"message": request.message, "context": request.context})

    # 1. PII Sanitization
    pii_map = extract_pii(request.message)
    sanitized_message = sanitize_pii(request.message)

    # 2. Routing
    route = route_request(sanitized_message)

    # 3. Execution
    task_id = str(uuid.uuid4())
    result = None

    if route == "einvois":
        result_str = process_einvois(sanitized_message)
    elif route == "hr":
        result_str = process_hr(sanitized_message)
    else:
        raise HTTPException(status_code=400, detail="Could not determine routing intent.")

    # 4. PII Rehydration
    rehydrated_result = rehydrate_pii(result_str, pii_map)

    try:
        result = json.loads(rehydrated_result)
    except:
        result = {"raw_output": rehydrated_result}


    # 5. Store in pending state (HITL Mock)
    PENDING_TASKS[task_id] = {
        "route": route,
        "payload": result,
        "status": "pending_approval"
    }

    log_event("task_created", {"task_id": task_id, "route": route, "status": "pending_approval"})

    # Audit logging
    log_path = os.getenv("AUDIT_LOG_PATH", "audit_transcript.jsonl")
    try:
        with open(log_path, "a") as f:
            log_entry = {
                "event_type": "react_loop_start",
                "payload": {"context": sanitized_message, "route": route, "task_id": task_id}
            }
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        print(f"Failed to write audit log: {e}")

    return {
        "status": "success",
        "task_id": task_id,
        "route": route,
        "message": "Task queued for approval.",
        "preview": result
    }

@router.post("/ingest/unstructured")
def ingest_unstructured(payload: dict):
    request = IngestRequest(
        message=payload.get("raw_text", ""),
        context={"source": payload.get("source"), "type": payload.get("context_type")}
    )
    return ingest_data(request)
