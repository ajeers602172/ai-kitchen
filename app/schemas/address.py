from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AddressCreate(BaseModel):
    label: Optional[str] = "Home"
    line1: str
    line2: Optional[str] = None
    city: str
    state: str
    pincode: str
    is_default: Optional[bool] = False


class AddressOut(BaseModel):
    id: int
    user_id: int
    label: str
    line1: str
    line2: Optional[str]
    city: str
    state: str
    pincode: str
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True
