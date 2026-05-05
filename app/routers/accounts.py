from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, UserRole, Account, Transaction, TransactionType
from ..schemas import BalanceAdjustIn, TransactionOut
from ..deps import require_roles, get_current_user

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


def _adjust(db: Session, account: Account, amount: Decimal, ttype: TransactionType,
            recorded_by: int, note: str | None = None, ref: str | None = None) -> Transaction:
    account.current_balance = (account.current_balance or Decimal(0)) + amount
    tx = Transaction(
        account_id=account.id, type=ttype, amount=abs(amount),
        balance_after=account.current_balance, reference_id=ref,
        note=note, recorded_by=recorded_by,
    )
    db.add(tx)
    return tx


@router.post("/{user_id}/deposit", response_model=TransactionOut)
def deposit(user_id: int, data: BalanceAdjustIn, db: Session = Depends(get_db),
            actor: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    acc = db.query(Account).filter(Account.user_id == user_id).first()
    if not acc: raise HTTPException(404, "Account not found")
    tx = _adjust(db, acc, Decimal(str(data.amount)), TransactionType.deposit, actor.id, data.note)
    db.commit(); db.refresh(tx)
    return tx


@router.post("/{user_id}/withdraw", response_model=TransactionOut)
def withdraw(user_id: int, data: BalanceAdjustIn, db: Session = Depends(get_db),
             actor: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    acc = db.query(Account).filter(Account.user_id == user_id).first()
    if not acc: raise HTTPException(404, "Account not found")
    tx = _adjust(db, acc, -Decimal(str(data.amount)), TransactionType.adjustment, actor.id, data.note)
    db.commit(); db.refresh(tx)
    return tx


@router.get("/me/balance")
def my_balance(user: User = Depends(get_current_user)):
    return {"balance": float(user.account.current_balance) if user.account else 0}
