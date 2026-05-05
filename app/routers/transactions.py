from datetime import datetime, timedelta
from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, UserRole, Transaction, TransactionType
from ..schemas import TransactionOut
from ..deps import get_current_user, require_roles

router = APIRouter(prefix="/api", tags=["transactions"])


@router.get("/transactions/me", response_model=list[TransactionOut])
def my_tx(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not user.account: return []
    return db.query(Transaction).filter(Transaction.account_id == user.account.id)\
        .order_by(Transaction.id.desc()).limit(100).all()


@router.get("/transactions", response_model=list[TransactionOut])
def all_tx(db: Session = Depends(get_db),
           _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    return db.query(Transaction).order_by(Transaction.id.desc()).limit(500).all()


@router.get("/analytics/me")
def analytics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not user.account:
        return {"daily": [], "totals": {"deposits": 0, "spending": 0, "savings": 0}}
    since = datetime.utcnow() - timedelta(days=30)
    txs = db.query(Transaction).filter(
        Transaction.account_id == user.account.id,
        Transaction.created_at >= since,
    ).all()
    by_day: dict[str, dict[str, float]] = defaultdict(lambda: {"deposits": 0, "spending": 0})
    deposits = spending = 0.0
    for t in txs:
        day = t.created_at.strftime("%Y-%m-%d")
        amt = float(t.amount)
        if t.type == TransactionType.deposit:
            by_day[day]["deposits"] += amt; deposits += amt
        elif t.type == TransactionType.purchase:
            by_day[day]["spending"] += amt; spending += amt
    daily = [{"date": d, **vals} for d, vals in sorted(by_day.items())]
    return {"daily": daily, "totals": {
        "deposits": deposits, "spending": spending,
        "savings": deposits - spending,
    }}
