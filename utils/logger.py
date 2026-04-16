from datetime import UTC
import json
import logging
import datetime
from datetime import timezone
from pathlib import Path

# Setup simple file logger for structured JSONL format
LOG_FILE = Path("audit_transcript.jsonl")

def log_event(event_type: str, details: dict):
    """
    Append an event to the JSONL transcript file for auditability.
    """
    entry = {
        "timestamp": datetime.datetime.now(timezone.utc).isoformat() + "Z",
        "event_type": event_type,
        "details": details
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")

# General application logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("z-claw")
