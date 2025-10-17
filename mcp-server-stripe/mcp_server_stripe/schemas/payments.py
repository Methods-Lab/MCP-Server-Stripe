from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class CreatePaymentIntentInput(BaseModel):
    amount: int = Field(..., description="Amount in cents.")
    currency: str = Field(default="usd")
    customer: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None
    payment_method_types: List[str] = Field(default=["card"])
    capture_method: str = Field(default="automatic", description="One of automatic or manual.")

class ConfirmPaymentIntentInput(BaseModel):
    payment_intent_id: str
    payment_method: Optional[str] = None

class CapturePaymentIntentInput(BaseModel):
    payment_intent_id: str
    amount_to_capture: Optional[int] = None

class ListPaymentsInput(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    customer: Optional[str] = None
    starting_after: Optional[str] = None

class PaymentOutput(BaseModel):
    id: str
    amount: int
    currency: str
    status: str
    customer: Optional[str] = None
    description: Optional[str] = None
    created: int
    client_secret: Optional[str] = None

class ListPaymentsOutput(BaseModel):
    data: List[PaymentOutput]
    has_more: bool
