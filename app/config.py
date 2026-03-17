import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ai_kitchen.db")
JWT_SECRET = os.getenv("JWT_SECRET", "changeme")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24
UPI_VPA = os.getenv("UPI_VPA", "test@upi")
UPLOAD_DIR = "uploads"
QR_DIR = "uploads/qrcodes"
BLOG_DIR = "uploads/blogs"
