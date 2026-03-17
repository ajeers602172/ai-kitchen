import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, profile, address, products, cart, orders, recipe, blogs, admin
from app.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-seed the database on first startup
    try:
        from seed import seed
        from app.database import SessionLocal
        db = SessionLocal()
        seed(db)
    except Exception as e:
        print(f"[Startup] Seed skipped (run migrations first): {e}")
    yield


app = FastAPI(title="AI Kitchen", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads/qrcodes", exist_ok=True)
os.makedirs("uploads/blogs", exist_ok=True)

app.mount("/static", StaticFiles(directory="uploads"), name="static")

if os.path.isdir("frontend"):
    app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")

app.include_router(auth.router,     prefix="/api/v1")
app.include_router(profile.router,  prefix="/api/v1")
app.include_router(address.router,  prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(cart.router,     prefix="/api/v1")
app.include_router(orders.router,   prefix="/api/v1")
app.include_router(recipe.router,   prefix="/api/v1")
app.include_router(blogs.router,    prefix="/api/v1")
app.include_router(admin.router,    prefix="/api/v1")

Base.metadata.create_all(bind=engine)

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}
