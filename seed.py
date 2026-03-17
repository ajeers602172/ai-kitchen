"""
Seed script — adds 40+ edible products and an admin user.
Run: python seed.py
Also called automatically on first startup via app/main.py
"""
from app.database import SessionLocal
from app.models.product import Product
from app.models.user import User, UserSettings
from app.services.auth_service import hash_password

PRODUCTS = [
    # Vegetables
    {"name": "Fresh Tomatoes",      "price": 30.00,  "unit": "kg",      "category": "Vegetables"},
    {"name": "Onions",              "price": 20.00,  "unit": "kg",      "category": "Vegetables"},
    {"name": "Garlic",              "price": 60.00,  "unit": "250g",    "category": "Vegetables"},
    {"name": "Ginger",              "price": 50.00,  "unit": "250g",    "category": "Vegetables"},
    {"name": "Fresh Spinach",       "price": 25.00,  "unit": "bunch",   "category": "Vegetables"},
    {"name": "Carrots",             "price": 35.00,  "unit": "kg",      "category": "Vegetables"},
    {"name": "Potatoes",            "price": 22.00,  "unit": "kg",      "category": "Vegetables"},
    {"name": "Broccoli",            "price": 70.00,  "unit": "piece",   "category": "Vegetables"},
    {"name": "Capsicum (Bell Pepper)", "price": 55.00,"unit": "kg",     "category": "Vegetables"},
    {"name": "Cauliflower",         "price": 40.00,  "unit": "piece",   "category": "Vegetables"},
    {"name": "Fresh Coriander",     "price": 10.00,  "unit": "bunch",   "category": "Vegetables"},
    {"name": "Green Chilli",        "price": 30.00,  "unit": "250g",    "category": "Vegetables"},
    # Grains
    {"name": "Basmati Rice",        "price": 80.00,  "unit": "kg",      "category": "Grains"},
    {"name": "Whole Wheat Flour",   "price": 45.00,  "unit": "kg",      "category": "Grains"},
    {"name": "Sooji / Semolina",    "price": 38.00,  "unit": "kg",      "category": "Grains"},
    {"name": "Rolled Oats",         "price": 90.00,  "unit": "500g",    "category": "Grains"},
    {"name": "Besan (Gram Flour)",  "price": 55.00,  "unit": "kg",      "category": "Grains"},
    {"name": "Bread (Brown)",       "price": 45.00,  "unit": "loaf",    "category": "Grains"},
    # Pulses
    {"name": "Toor Dal",            "price": 90.00,  "unit": "kg",      "category": "Pulses"},
    {"name": "Moong Dal",           "price": 95.00,  "unit": "kg",      "category": "Pulses"},
    {"name": "Chana Dal",           "price": 80.00,  "unit": "kg",      "category": "Pulses"},
    {"name": "Rajma (Kidney Beans)","price": 110.00, "unit": "kg",      "category": "Pulses"},
    {"name": "Black Chickpeas",     "price": 85.00,  "unit": "kg",      "category": "Pulses"},
    # Dairy
    {"name": "Paneer",              "price": 120.00, "unit": "250g",    "category": "Dairy"},
    {"name": "Dahi (Curd)",         "price": 50.00,  "unit": "500g",    "category": "Dairy"},
    {"name": "Amul Butter",         "price": 60.00,  "unit": "100g",    "category": "Dairy"},
    {"name": "Toned Milk",          "price": 28.00,  "unit": "500ml",   "category": "Dairy"},
    {"name": "Coconut Milk",        "price": 55.00,  "unit": "400ml",   "category": "Dairy"},
    {"name": "Fresh Cream",         "price": 75.00,  "unit": "200ml",   "category": "Dairy"},
    # Meat & Seafood
    {"name": "Chicken Breast",      "price": 250.00, "unit": "kg",      "category": "Meat"},
    {"name": "Chicken Curry Cut",   "price": 180.00, "unit": "kg",      "category": "Meat"},
    {"name": "Mutton (Bone-in)",    "price": 700.00, "unit": "kg",      "category": "Meat"},
    {"name": "Eggs (Farm Fresh)",   "price": 70.00,  "unit": "dozen",   "category": "Eggs"},
    {"name": "Prawns (Medium)",     "price": 350.00, "unit": "kg",      "category": "Seafood"},
    {"name": "Rohu Fish",           "price": 200.00, "unit": "kg",      "category": "Seafood"},
    # Spices
    {"name": "Turmeric Powder",     "price": 45.00,  "unit": "100g",    "category": "Spices"},
    {"name": "Red Chilli Powder",   "price": 50.00,  "unit": "100g",    "category": "Spices"},
    {"name": "Cumin Seeds",         "price": 35.00,  "unit": "100g",    "category": "Spices"},
    {"name": "Garam Masala",        "price": 60.00,  "unit": "100g",    "category": "Spices"},
    {"name": "Coriander Powder",    "price": 40.00,  "unit": "100g",    "category": "Spices"},
    {"name": "Mustard Seeds",       "price": 30.00,  "unit": "100g",    "category": "Spices"},
    # Oils
    {"name": "Mustard Oil",         "price": 150.00, "unit": "litre",   "category": "Oils"},
    {"name": "Sunflower Oil",       "price": 130.00, "unit": "litre",   "category": "Oils"},
    {"name": "Pure Ghee",           "price": 320.00, "unit": "500ml",   "category": "Oils"},
    # Fruits
    {"name": "Bananas",             "price": 40.00,  "unit": "dozen",   "category": "Fruits"},
    {"name": "Apples (Shimla)",     "price": 120.00, "unit": "kg",      "category": "Fruits"},
    {"name": "Mangoes (Alphonso)",  "price": 300.00, "unit": "dozen",   "category": "Fruits"},
    {"name": "Lemons",              "price": 30.00,  "unit": "6 pcs",   "category": "Fruits"},
    {"name": "Coconut (Fresh)",     "price": 30.00,  "unit": "piece",   "category": "Fruits"},
    # Condiments / Sweeteners
    {"name": "Salt (Iodised)",      "price": 20.00,  "unit": "kg",      "category": "Condiments"},
    {"name": "Sugar",               "price": 42.00,  "unit": "kg",      "category": "Condiments"},
    {"name": "Jaggery",             "price": 65.00,  "unit": "500g",    "category": "Condiments"},
    {"name": "Tamarind",            "price": 40.00,  "unit": "200g",    "category": "Condiments"},
]


def seed(db=None):
    close_after = db is None
    if db is None:
        db = SessionLocal()
    try:
        existing = db.query(Product).first()
        if not existing:
            for p in PRODUCTS:
                db.add(Product(**p))
            db.commit()
            print(f"[Seed] Added {len(PRODUCTS)} edible products.")
        else:
            print("[Seed] Products already exist — skipping.")

        admin = db.query(User).filter(User.email == "admin@aikitchen.com").first()
        if not admin:
            admin = User(
                email="admin@aikitchen.com",
                username="admin",
                hashed_password=hash_password("Admin@1234"),
                role="admin",
            )
            db.add(admin)
            db.flush()
            db.add(UserSettings(user_id=admin.id, allergies=[], diet_preferences=[]))
            db.commit()
            print("[Seed] Admin created: admin@aikitchen.com / Admin@1234")
        else:
            print("[Seed] Admin already exists — skipping.")

        print("[Seed] Done.")
    except Exception as e:
        print(f"[Seed] Error: {e}")
        db.rollback()
    finally:
        if close_after:
            db.close()


if __name__ == "__main__":
    seed()
