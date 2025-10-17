from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class GetBalanceOutput(BaseModel):
    available: List[Dict[str, Any]]
    pending: List[Dict[str, Any]]

class GetPayoutScheduleOutput(BaseModel):
    delay_days: Optional[int] = None
    interval: str
    monthly_anchor: Optional[int] = None
    weekly_anchor: Optional[str] = None
