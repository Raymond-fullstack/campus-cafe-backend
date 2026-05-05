from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, UserRole, UserStatus, Account
from ..schemas import UserOut, UserUpdateIn, StaffCreateIn
from ..core.security import hash_password
from ..core.config import settings
from ..deps import require_roles, get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


def _out(u: User):
    return {
        "id": u.id, "full_name": u.full_name, "email": u.email, "phone": u.phone,
        "role": u.role, "status": u.status, "must_change_password": u.must_change_password,
        "created_at": u.created_at,
        "balance": float(u.account.current_balance) if u.account else 0,
    }


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db),
               _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    return [_out(u) for u in db.query(User).order_by(User.id.desc()).all()]


@router.get("/me", response_model=UserOut)
def my_profile(user: User = Depends(get_current_user)):
    return _out(user)


@router.patch("/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdateIn, db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    u = db.query(User).get(user_id)
    if not u: raise HTTPException(404, "User not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(u, k, v)
    db.commit(); db.refresh(u)
    return _out(u)


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    u = db.query(User).get(user_id)
    if not u: raise HTTPException(404, "User not found")
    db.delete(u); db.commit()
    return {"ok": True}


@router.post("/staff", response_model=UserOut)
def create_staff(data: StaffCreateIn, db: Session = Depends(get_db),
                 _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    if data.role not in (UserRole.cashier, UserRole.staff):
        raise HTTPException(400, "Role must be cashier or staff")
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already exists")
    u = User(
        full_name=data.full_name, email=data.email, phone=data.phone,
        password_hash=hash_password(settings.DEFAULT_STAFF_PASSWORD),
        role=data.role, status=UserStatus.active, must_change_password=True,
    )
    db.add(u); db.flush()
    db.add(Account(user_id=u.id, current_balance=0))
    db.commit(); db.refresh(u)
    return _out(u)
