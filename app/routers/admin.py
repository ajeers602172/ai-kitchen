from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.database import get_db
from app.dependencies import require_admin
from app.models.user import User
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.blog import Blog

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def admin_stats(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar()
    total_orders = db.query(func.count(Order.id)).scalar()
    total_revenue = db.query(func.sum(Order.total_amount)).scalar() or 0
    orders_per_day = (
        db.query(
            func.date(Order.created_at).label("date"),
            func.count(Order.id).label("count"),
        )
        .group_by(func.date(Order.created_at))
        .order_by(desc("date"))
        .limit(30)
        .all()
    )
    most_ordered = (
        db.query(
            OrderItem.product_name_snapshot,
            func.sum(OrderItem.quantity).label("total_qty"),
        )
        .group_by(OrderItem.product_name_snapshot)
        .order_by(desc("total_qty"))
        .limit(10)
        .all()
    )
    return {
        "total_users": total_users,
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "orders_per_day": [{"date": str(r.date), "count": r.count} for r in orders_per_day],
        "most_ordered_products": [
            {"product": r.product_name_snapshot, "total_qty": r.total_qty}
            for r in most_ordered
        ],
    }


@router.get("/users")
def list_users(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(User).all()


@router.get("/blogs")
def list_all_blogs(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Blog).order_by(Blog.created_at.desc()).all()
