from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class CreateProductWithPriceInput(BaseModel):
    name: str = Field(..., description="The name of the product.")
    description: Optional[str] = None
    amount: int = Field(..., description="The unit amount in cents.")
    currency: str = Field(default="usd", description="Three-letter ISO currency code.")
    interval: Optional[str] = Field(None, description="One of day, week, month, or year for recurring prices.")

class ProductOutput(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    active: bool
    livemode: bool
    default_price: Optional[str] = None

class ListProductsInput(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    active: Optional[bool] = None

class ListProductsOutput(BaseModel):
    data: List[ProductOutput]
    has_more: bool
