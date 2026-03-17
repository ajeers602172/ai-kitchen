from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.recipe import RecipeHistory
from app.schemas.recipe import RecipeGenerateText, RecipeOut, OCRIngredientResult
from app.services.recipe_service import (
    validate_and_filter_ingredients,
    apply_allergy_filter,
    generate_recipe,
    save_recipe,
    get_user_allergies,
)
from app.services.ocr_service import extract_text_from_image, parse_ingredients_from_text

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("/generate/text", response_model=RecipeOut)
def generate_from_text(
    payload: RecipeGenerateText,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    valid, invalid = validate_and_filter_ingredients(payload.ingredients)
    if not valid:
        raise HTTPException(
            status_code=400,
            detail=f"No valid food items found. Invalid: {invalid}",
        )
    allergies = get_user_allergies(db, current_user.id)
    safe_ingredients, substitutes = apply_allergy_filter(valid, allergies)
    recipe = generate_recipe(safe_ingredients, substitutes)
    entry = save_recipe(db, current_user.id, recipe, payload.ingredients)
    return entry


@router.post("/ocr/extract", response_model=OCRIngredientResult)
async def extract_ingredients_from_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    image_bytes = await file.read()
    try:
        text = extract_text_from_image(image_bytes)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    ingredients = parse_ingredients_from_text(text)
    return OCRIngredientResult(
        detected_ingredients=ingredients,
        message="Review and edit the list before generating a recipe",
    )


@router.post("/generate/from-ocr", response_model=RecipeOut)
def generate_from_ocr_confirmed(
    payload: RecipeGenerateText,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_from_text.__wrapped__(payload, current_user, db) if hasattr(generate_from_text, '__wrapped__') else generate_from_text(payload, current_user, db)


@router.get("/history", response_model=List[RecipeOut])
def get_recipe_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(RecipeHistory)
        .filter(RecipeHistory.user_id == current_user.id)
        .order_by(RecipeHistory.created_at.desc())
        .all()
    )
