from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import (User, UserRole, Order, OrderItem, OrderType, OrderStatus,
                       Meal, FoodItem, Account, Transaction, TransactionType)
from ..schemas import OrderIn, OrderOut, OrderItemOut
from ..deps import get_current_user, require_roles

router = APIRouter(prefix="/api/orders", tags=["orders"])


def _serialize(o: Order) -> dict:
    items = []
    for it in o.items:
        name = it.meal.name if it.meal else (it.food_item.name if it.food_item else None)
        items.append({
            "id": it.id, "meal_id": it.meal_id, "food_item_id": it.food_item_id,
            "quantity": it.quantity, "subtotal": float(it.subtotal), "name": name,
        })
    return {
        "id": o.id, "user_id": o.user_id,
        "user_name": o.user.full_name if o.user else None,
        "order_type": o.order_type, "total_amount": float(o.total_amount),
        "status": o.status, "created_at": o.created_at,
        "approved_by": o.approved_by, "items": items,
    }


@router.get("", response_model=list[OrderOut])
def list_orders(status: str | None = None, mine: bool = False,
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    q = db.query(Order)
    if mine or user.role == UserRole.user:
        q = q.filter(Order.user_id == user.id)
    if status:
        q = q.filter(Order.status == status)
    return [_serialize(o) for o in q.order_by(Order.id.desc()).all()]


@router.post("", response_model=OrderOut)
def create_order(data: OrderIn, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    if not data.items:
        raise HTTPException(400, "Order must have items")
    order = Order(user_id=user.id, order_type=data.order_type, status=OrderStatus.pending,
                  total_amount=Decimal(0))
    db.add(order); db.flush()

    total = Decimal(0)
    for it in data.items:
        if data.order_type == OrderType.plate:
            if not it.meal_id: raise HTTPException(400, "meal_id required for plate")
            meal = db.query(Meal).get(it.meal_id)
            if not meal or not meal.is_available: raise HTTPException(400, "Meal unavailable")
            price = Decimal(str(meal.price))
            if meal.discount_percentage:
                price = price * (Decimal(100) - Decimal(str(meal.discount_percentage))) / Decimal(100)
            sub = price * it.quantity
            db.add(OrderItem(order_id=order.id, meal_id=meal.id, quantity=it.quantity, subtotal=sub))
            total += sub
        else:
            if not it.food_item_id: raise HTTPException(400, "food_item_id required for custom")
            fi = db.query(FoodItem).get(it.food_item_id)
            if not fi or not fi.is_available: raise HTTPException(400, "Food item unavailable")
            sub = Decimal(str(fi.price)) * it.quantity
            db.add(OrderItem(order_id=order.id, food_item_id=fi.id, quantity=it.quantity, subtotal=sub))
            total += sub
    order.total_amount = total
    db.commit(); db.refresh(order)
    return _serialize(order)


@router.post("/{order_id}/approve", response_model=OrderOut)
def approve_order(order_id: int, db: Session = Depends(get_db),
                  actor: User = Depends(require_roles(UserRole.cashier, UserRole.manager, UserRole.super_admin))):
    o = db.query(Order).get(order_id)
    if not o: raise HTTPException(404, "Order not found")
    if o.status != OrderStatus.pending: raise HTTPException(400, "Order not pending")
    acc = db.query(Account).filter(Account.user_id == o.user_id).first()
    if not acc: raise HTTPException(400, "User has no account")
    acc.current_balance = (acc.current_balance or Decimal(0)) - Decimal(str(o.total_amount))
    db.add(Transaction(
        account_id=acc.id, type=TransactionType.purchase,
        amount=Decimal(str(o.total_amount)), balance_after=acc.current_balance,
        reference_id=f"ORDER-{o.id}", recorded_by=actor.id,
        note=f"Order #{o.id} approved",
    ))
    o.status = OrderStatus.approved
    o.approved_by = actor.id
    db.commit(); db.refresh(o)
    return _serialize(o)


@router.post("/{order_id}/reject", response_model=OrderOut)
def reject_order(order_id: int, db: Session = Depends(get_db),
                 actor: User = Depends(require_roles(UserRole.cashier, UserRole.manager, UserRole.super_admin))):
    o = db.query(Order).get(order_id)
    if not o: raise HTTPException(404, "Order not found")
    if o.status != OrderStatus.pending: raise HTTPException(400, "Order not pending")
    o.status = OrderStatus.rejected
    o.approved_by = actor.id
    db.commit(); db.refresh(o)
    return _serialize(o)
