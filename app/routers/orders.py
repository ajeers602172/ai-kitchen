import asyncio
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.order import Order, OrderTrackingEvent
from app.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate, OrderCreatedOut
from app.services.order_service import create_order_from_cart, update_order_status

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderCreatedOut, status_code=201)
def place_order(
    payload: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        result = create_order_from_cart(db, current_user.id, payload.address_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[OrderOut])
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.created_at.desc()).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.put("/{order_id}/status", response_model=OrderOut)
def change_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        return update_order_status(db, order_id, payload.status, payload.note)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{order_id}/track/sse")
async def track_order_sse(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    async def event_stream():
        last_event_id = 0
        for _ in range(120):
            events = (
                db.query(OrderTrackingEvent)
                .filter(
                    OrderTrackingEvent.order_id == order_id,
                    OrderTrackingEvent.id > last_event_id,
                )
                .order_by(OrderTrackingEvent.id)
                .all()
            )
            for ev in events:
                last_event_id = ev.id
                data = f"data: {{\"status\": \"{ev.status}\", \"note\": \"{ev.note or ''}\"}}\n\n"
                yield data
            await asyncio.sleep(3)

    return StreamingResponse(event_stream(), media_type="text/event-stream")
