import re
from typing import List, Tuple, Dict, Optional
from sqlalchemy.orm import Session
from app.models.recipe import RecipeHistory
from app.models.user import UserSettings

FOOD_TERMS = {
    "tomato", "potato", "onion", "garlic", "ginger", "carrot", "spinach", "rice",
    "wheat", "flour", "sugar", "salt", "pepper", "chicken", "mutton", "beef",
    "fish", "egg", "milk", "butter", "oil", "cheese", "paneer", "dal", "lentil",
    "beans", "pea", "cabbage", "cauliflower", "brinjal", "eggplant", "pumpkin",
    "cucumber", "radish", "turnip", "corn", "mushroom", "tofu", "soy", "cumin",
    "turmeric", "chili", "coriander", "cardamom", "clove", "cinnamon", "bay",
    "vinegar", "lemon", "lime", "orange", "apple", "banana", "mango", "grape",
    "strawberry", "blueberry", "almond", "cashew", "walnut", "peanut", "coconut",
    "yogurt", "cream", "honey", "jaggery", "pasta", "noodle", "bread", "oat",
    "barley", "semolina", "besan", "maida", "mustard", "fenugreek", "celery",
    "lettuce", "kale", "broccoli", "asparagus", "zucchini", "artichoke", "leek",
    "shrimp", "prawn", "crab", "lobster", "salmon", "tuna", "sardine", "herring",
}

ALLERGY_SUBSTITUTES: Dict[str, str] = {
    "milk": "oat milk",
    "egg": "flax egg (1 tbsp flaxseed + 3 tbsp water)",
    "wheat": "gluten-free flour",
    "flour": "almond flour",
    "peanut": "sunflower seed butter",
    "soy": "coconut aminos",
    "fish": "hearts of palm",
    "shrimp": "king oyster mushroom",
}


def normalize_ingredient(word: str) -> str:
    return word.strip().lower()


def is_food_term(word: str) -> bool:
    norm = normalize_ingredient(word)
    if norm in FOOD_TERMS:
        return True
    return False


def validate_and_filter_ingredients(raw: str) -> Tuple[List[str], List[str]]:
    words = re.split(r"[,\n]+", raw)
    valid, invalid = [], []
    for w in words:
        w = w.strip()
        if not w:
            continue
        if is_food_term(w):
            valid.append(normalize_ingredient(w))
        else:
            invalid.append(w)
    return valid, invalid


def apply_allergy_filter(
    ingredients: List[str], allergies: List[str]
) -> Tuple[List[str], Dict[str, str]]:
    safe = []
    substitutes = {}
    allergy_set = {a.lower() for a in allergies}
    for ing in ingredients:
        flagged = any(a in ing for a in allergy_set)
        if flagged:
            sub = ALLERGY_SUBSTITUTES.get(ing, f"allergy-safe alternative to {ing}")
            substitutes[ing] = sub
        else:
            safe.append(ing)
    return safe, substitutes


def generate_recipe(ingredients: List[str], substitutes: Dict[str, str]) -> Dict:
    all_items = ingredients + list(substitutes.values())
    title = f"{ingredients[0].title()} Delight" if ingredients else "Chef's Special"
    steps = [
        f"Gather all ingredients: {', '.join(all_items)}.",
        "Wash and prep all vegetables.",
        f"Heat oil in a pan and sauté {ingredients[0] if ingredients else 'base ingredients'}.",
        "Add remaining ingredients and cook for 10 minutes.",
        "Season with salt and pepper to taste.",
        "Serve hot and enjoy!",
    ]
    return {
        "title": title,
        "ingredients": all_items,
        "steps": steps,
        "time_minutes": 30,
        "substitutes": substitutes,
    }


def save_recipe(db: Session, user_id: int, recipe: Dict, input_text: str) -> RecipeHistory:
    entry = RecipeHistory(
        user_id=user_id,
        title=recipe["title"],
        ingredients=recipe["ingredients"],
        steps=recipe["steps"],
        time_minutes=recipe.get("time_minutes"),
        input_ingredients=input_text,
        substitutes=recipe.get("substitutes", {}),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_user_allergies(db: Session, user_id: int) -> List[str]:
    settings = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    if settings and settings.allergies:
        return settings.allergies
    return []
