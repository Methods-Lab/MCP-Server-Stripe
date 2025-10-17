from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class GetCustomerInput(BaseModel):
    customer_id: str = Field(..., description="The ID of the customer to retrieve (starts with cus_)")

class CreateCustomerInput(BaseModel):
    email: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None
    phone: Optional[str] = None

class UpdateCustomerInput(BaseModel):
    customer_id: str
    email: Optional[str] = None
    name: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None

class SearchCustomersInput(BaseModel):
    query: str = Field(..., description="Stripe search query (e.g., 'email:\"foo@bar.com\"')")
    limit: int = Field(default=10, ge=1, le=100)

class CustomerOutput(BaseModel):
    id: str
    email: Optional[str] = None
    name: Optional[str] = None
    currency: Optional[str] = None
    created: int
    metadata: Dict[str, Any]
    livemode: bool

class SearchCustomersOutput(BaseModel):
    data: List[CustomerOutput]
    has_more: bool
