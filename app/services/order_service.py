import os
import qrcode
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderTrackingEvent
from app.config import QR_DIR, UPI_VPA


def build_upi_uri(amount: Decimal, order_id: int) -> str:
    return (
        f"upi://pay?pa={UPI_VPA}&pn=AI%20Kitchen"
        f"&am={amount}&cu=INR&tn=Order%20{order_id}"
    )


def generate_qr_png(upi_uri: str, order_id: int) -> str:
    os.makedirs(QR_DIR, exist_ok=True)
    file_path = os.path.join(QR_DIR, f"{order_id}.png")
    img = qrcode.make(upi_uri)
    img.save(file_path)
    return file_path


def create_order_from_cart(db: Session, user_id: int, address_id: int | None) -> dict:
    cart_items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    if not cart_items:
        raise ValueError("Cart is empty")

    total = Decimal("0.00")
    for item in cart_items:
        total += Decimal(str(item.product.price)) * item.quantity

    order = Order(
        user_id=user_id,
        address_id=address_id,
        total_amount=total,
        status="PENDING_PAYMENT",
        payment_status="UNPAID",
    )
    db.add(order)
    db.flush()

    for ci in cart_items:
        oi = OrderItem(
            order_id=order.id,
            product_id=ci.product_id,
            product_name_snapshot=ci.product.name,
            unit_price_snapshot=ci.product.price,
            quantity=ci.quantity,
            subtotal=Decimal(str(ci.product.price)) * ci.quantity,
        )
        db.add(oi)

    upi_uri = build_upi_uri(total, order.id)
    try:
        qr_path = generate_qr_png(upi_uri, order.id)
    except Exception as e:
        db.rollback()
        raise RuntimeError(f"QR generation failed: {e}")

    order.qr_code_path = qr_path

    tracking = OrderTrackingEvent(
        order_id=order.id, status="PENDING_PAYMENT", note="Order created"
    )
    db.add(tracking)

    for ci in cart_items:
        db.delete(ci)

    db.commit()
    db.refresh(order)

    qr_url = f"/static/qrcodes/{order.id}.png"
    return {"order_id": order.id, "total_amount": total, "qr_code_url": qr_url}


def update_order_status(
    db: Session, order_id: int, new_status: str, note: str | None = None
) -> Order:
    valid_statuses = [
        "PENDING_PAYMENT", "PAID", "PACKING", "SHIPPED", "DELIVERED", "CANCELLED"
    ]
    if new_status not in valid_statuses:
        raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise ValueError("Order not found")
    order.status = new_status
    if new_status == "PAID":
        order.payment_status = "PAID"
    event = OrderTrackingEvent(order_id=order_id, status=new_status, note=note)
    db.add(event)
    db.commit()
    db.refresh(order)
    return order
