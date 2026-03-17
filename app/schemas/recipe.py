from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class RecipeGenerateText(BaseModel):
    ingredients: str


class RecipeOut(BaseModel):
    id: int
    user_id: int
    title: str
    ingredients: List[str]
    steps: List[str]
    time_minutes: Optional[int]
    input_ingredients: Optional[str]
    substitutes: Dict
    created_at: datetime

    class Config:
        from_attributes = True


class OCRIngredientResult(BaseModel):
    detected_ingredients: List[str]
    message: str
