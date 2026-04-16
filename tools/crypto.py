import hashlib
import json
from typing import Dict, Any

def calculate_sha256(data: Dict[str, Any]) -> str:
    """
    Generate a SHA256 hash of the payload content.
    Mandatory for LHDN submission.
    """
    try:
        # Sort keys to ensure deterministic hashing
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode('utf-8')).hexdigest()
    except Exception as e:
        return str(e)
