from typing import Optional, List
from pydantic import BaseModel, Field

class CreateInvoiceInput(BaseModel):
    customer: str = Field(..., description="The ID of the customer to bill.")
    auto_advance: bool = Field(default=True)
    collection_method: str = Field(default="charge_automatically")
    description: Optional[str] = None

class FinalizeInvoiceInput(BaseModel):
    invoice_id: str

class SendInvoiceInput(BaseModel):
    invoice_id: str

class InvoiceOutput(BaseModel):
    id: str
    customer: str
    amount_due: int
    amount_paid: int
    status: str
    hosted_invoice_url: Optional[str] = None
    invoice_pdf: Optional[str] = None
