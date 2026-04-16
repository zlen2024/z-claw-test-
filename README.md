# GLM z-claw MVP

This project is a Proof of Concept (PoC) for GLM z-claw, an enterprise-grade agentic workflow system tailored for Malaysian SMEs. It uses FastAPI for the backend API and ZhipuAI's GLM models (GLM-4-Air for routing and GLM-4-Plus for sub-agents, as placeholders for GLM-4.5-Air and GLM-5.1) to run a custom ReAct loop natively without LangChain.

## Setup

1. Configure `.env` with `ZHIPUAI_API_KEY`.
2. Install requirements: `pip install -r requirements.txt`.
3. Run: `uvicorn main:app --host 0.0.0.0 --port 8000`.

## Architecture
- **Control Plane**: FastAPI `/api/v1/ingest` and `/api/v1/approve`.
- **Router Agent**: Routes unstructured input to specific sub-agents.
- **LHDN MyInvois Sub-agent**: Maps unorganized data to compliant e-invoice fields, uses a crypto tool for SHA256 hashing.
- **HR Calculation Sub-agent**: Calculates EPF/EIS statutory deductions using deterministic tool tools.
- **ReAct Loop**: Natively handles tool-calling via function calling, logging outputs to `audit_transcript.jsonl`.
