from fastapi import FastAPI
from routers import ingest, approve

app = FastAPI(title="GLM z-claw API Gateway", version="1.0.0")

app.include_router(ingest.router, prefix="/api/v1")
app.include_router(approve.router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok"}
