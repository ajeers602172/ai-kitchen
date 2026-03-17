from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime


class ProductCreate(BaseModel):
    name: str
    price: Decimal
    unit: Optional[str] = "piece"
    category: str
    image: Optional[str] = None
    is_active: Optional[bool] = True


class ProductOut(BaseModel):
    id: int
    name: str
    price: Decimal
    unit: str
    category: str
    image: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
