# AI Kitchen — Full Stack FastAPI Application

## Stack
- **Backend**: FastAPI + Uvicorn
- **Database**: PostgreSQL + SQLAlchemy + Alembic
- **Auth**: JWT (python-jose + passlib/bcrypt)
- **QR Codes**: qrcode[pil] + UPI URI format
- **OCR**: pytesseract + Pillow
- **File uploads**: local filesystem (uploads/)

---

## Setup on Windows (VS Code)

### 1. Prerequisites
- Python 3.11+
- PostgreSQL installed and running
- Tesseract OCR installed: https://github.com/UB-Mannheim/tesseract/wiki
  - Add Tesseract to your PATH after install

### 2. Clone / open this folder in VS Code

### 3. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Set environment variables
Copy `.env.template` to `.env` and fill in your values:
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/ai_kitchen
JWT_SECRET=a-very-long-random-secret-string
UPI_VPA=yourname@upi
```

### 6. Create the database
```bash
# In psql or pgAdmin, run:
CREATE DATABASE ai_kitchen;
```

### 7. Run Alembic migrations
```bash
alembic upgrade head
```

### 8. Seed sample data
```bash
python seed.py
```
This creates 12 sample products and an admin account:
- Email: `admin@aikitchen.com`
- Password: `Admin@1234`

### 9. Start the server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 10. Open the app
- **Frontend (Zomato-style UI)**: http://localhost:8000/app/index.html
- **Swagger API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

> The frontend is served at `/app/` by FastAPI's static files handler.
> All API calls go to `http://localhost:8000/api/v1/...`

---

## API Overview

| Area | Prefix | Notes |
|------|--------|-------|
| Auth | `/api/v1/auth` | Register, Login |
| Profile | `/api/v1/profile` | Get profile, settings (allergies/diet) |
| Addresses | `/api/v1/addresses` | CRUD delivery addresses |
| Products | `/api/v1/products` | List/create/delete (admin) |
| Cart | `/api/v1/cart` | Add, update, remove, view |
| Orders | `/api/v1/orders` | Place order, view, track (SSE), admin status update |
| Recipes | `/api/v1/recipes` | Generate from text, OCR extract, history |
| Blogs | `/api/v1/blogs` | CRUD + image upload |
| Admin | `/api/v1/admin` | Stats, user list, blog moderation |

---

## Key Features

### Order Now + UPI QR (Transaction-Safe)
`POST /api/v1/orders/` — creates order rows, generates UPI QR PNG, all in one atomic DB transaction.
If QR file save fails, the DB inserts are rolled back.

QR payload format:
```
upi://pay?pa=<UPI_VPA>&pn=AI%20Kitchen&am=<AMOUNT>&cu=INR&tn=Order%20<ORDER_ID>
```

QR files stored at: `uploads/qrcodes/<order_id>.png`
Served via: `/static/qrcodes/<order_id>.png`

### Real-time Order Tracking (SSE)
`GET /api/v1/orders/{order_id}/track/sse` — streams order status updates as Server-Sent Events.

### AI Recipe Generator
- Text input: `POST /api/v1/recipes/generate/text`
- Image OCR: `POST /api/v1/recipes/ocr/extract` → review list → `POST /api/v1/recipes/generate/from-ocr`
- Validates edible items only, applies allergy filters, suggests substitutes

### Blog Images
Stored at `uploads/blogs/<blog_id>/<filename>` and served via `/static/blogs/...`

---

## Project Structure
```
ai-kitchen-project/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Env vars
│   ├── database.py          # SQLAlchemy engine/session
│   ├── dependencies.py      # JWT auth dependency injection
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic request/response schemas
│   ├── routers/             # FastAPI route handlers
│   └── services/            # Business logic
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial_schema.py
├── uploads/                 # Runtime file storage
│   ├── qrcodes/
│   └── blogs/
├── alembic.ini
├── requirements.txt
├── seed.py
├── .env.template
└── README.md
```
