from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

class CreateRefundInput(BaseModel):
    payment_intent: str = Field(..., description="The ID of the PaymentIntent to refund.")
    amount: Optional[int] = Field(None, description="Amount to refund in cents. If omitted, full refund.")
    reason: Optional[str] = Field(None, description="Reason for refund (duplicate, fraudulent, requested_by_customer)")
    confirmation_token: Optional[str] = Field(None, description="The confirmation token from the first stage (if required).")

class RefundOutput(BaseModel):
    id: str
    amount: int
    currency: str
    status: str
    payment_intent: str
    created: int
