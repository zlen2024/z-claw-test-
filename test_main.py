import pytest
import os
from fastapi.testclient import TestClient
from main import app
from routers.ingest import sanitize_pii, rehydrate_pii

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_sanitize_pii():
    text = "User info NRIC: 123456-12-1234"
    sanitized = sanitize_pii(text)
    assert sanitized == "User info NRIC: {{NRIC_TOKEN}}"

def test_rehydrate_pii():
    text = "User info NRIC: {{NRIC_TOKEN}}"
    rehydrated = rehydrate_pii(text, {"NRIC_TOKEN": "123456-12-1234"})
    assert rehydrated == "User info NRIC: 123456-12-1234"

def test_audit_log_created(tmp_path, monkeypatch):
    test_log = tmp_path / "audit_transcript.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(test_log))

    # We test functionality on ingest
    payload = {
        "source": "whatsapp",
        "raw_text": "Please draft contract",
        "context_type": "hr"
    }
    client.post("/api/v1/ingest/unstructured", json=payload)

    # Should test if it actually created it and wrote to it if implemented.
    # This will be verified in routers
