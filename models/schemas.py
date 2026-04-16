from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class IngestRequest(BaseModel):
    message: str = Field(..., description="Unstructured input text")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Optional context data")

class LHDNPayload(BaseModel):
    # Simplified subset of 55 fields
    buyer_name: str
    buyer_tin: str
    seller_name: str
    seller_tin: str
    invoice_number: str
    invoice_date: str
    total_amount: float
    tax_amount: float
    currency: str = "MYR"

class HRInput(BaseModel):
    salary: float
    age: Optional[int] = 30
    is_malaysian: Optional[bool] = True

class ApprovalRequest(BaseModel):
    task_id: str
    approved: bool
    comments: Optional[str] = None
