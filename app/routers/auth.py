from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, UserRole, UserStatus, Account
from ..schemas import RegisterIn, LoginIn, TokenOut, UserOut, ChangePasswordIn
from ..core.security import hash_password, verify_password, create_access_token
from ..deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _user_out(user: User) -> dict:
    return {
        "id": user.id, "full_name": user.full_name, "email": user.email,
        "phone": user.phone, "role": user.role, "status": user.status,
        "must_change_password": user.must_change_password,
        "created_at": user.created_at,
        "balance": float(user.account.current_balance) if user.account else 0,
    }


@router.post("/register", response_model=TokenOut)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    user = User(
        full_name=data.full_name, email=data.email, phone=data.phone,
        password_hash=hash_password(data.password), role=UserRole.user,
        status=UserStatus.active,
    )
    db.add(user); db.flush()
    db.add(Account(user_id=user.id, current_balance=0))
    db.commit(); db.refresh(user)
    token = create_access_token(user.id, user.role.value)
    return {"access_token": token, "user": _user_out(user)}


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    if user.status != UserStatus.active:
        raise HTTPException(403, "Account is not active")
    token = create_access_token(user.id, user.role.value)
    return {"access_token": token, "user": _user_out(user)}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return _user_out(user)


@router.post("/change-password")
def change_password(data: ChangePasswordIn, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(400, "Current password is incorrect")
    user.password_hash = hash_password(data.new_password)
    user.must_change_password = False
    db.commit()
    return {"ok": True}
