from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


class OrderCreate(BaseModel):
    address_id: Optional[int] = None


class OrderItemOut(BaseModel):
    id: int
    product_id: Optional[int]
    product_name_snapshot: str
    unit_price_snapshot: Decimal
    quantity: int
    subtotal: Decimal

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    user_id: int
    address_id: Optional[int]
    total_amount: Decimal
    status: str
    payment_status: str
    qr_code_path: Optional[str]
    created_at: datetime
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str
    note: Optional[str] = None


class OrderCreatedOut(BaseModel):
    order_id: int
    total_amount: Decimal
    qr_code_url: str
