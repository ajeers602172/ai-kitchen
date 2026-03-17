from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime
from app.schemas.product import ProductOut


class CartItemCreate(BaseModel):
    product_id: int
    quantity: Optional[int] = 1


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemOut(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    product: ProductOut
    created_at: datetime

    class Config:
        from_attributes = True
