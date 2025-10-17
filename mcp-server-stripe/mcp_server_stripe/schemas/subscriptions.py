from typing import List, Optional
from pydantic import BaseModel, Field

class ListSubscriptionsInput(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    customer: Optional[str] = None
    status: Optional[str] = None

class SubscriptionOutput(BaseModel):
    id: str
    customer: str
    status: str
    current_period_end: int
    plan_id: str

class ListSubscriptionsOutput(BaseModel):
    data: List[SubscriptionOutput]
    has_more: bool
