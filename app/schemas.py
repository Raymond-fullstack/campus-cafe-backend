from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from .models.user import UserRole, UserStatus
from .models.food_item import FoodCategory
from .models.order import OrderType, OrderStatus
from .models.transaction import TransactionType


# ---------- Auth ----------
class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = None
    password: str = Field(min_length=6, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=6, max_length=128)


# ---------- User ----------
class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str]
    role: UserRole
    status: UserStatus
    must_change_password: bool
    created_at: datetime
    balance: Optional[float] = 0
    model_config = ConfigDict(from_attributes=True)


class UserUpdateIn(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[UserStatus] = None
    role: Optional[UserRole] = None


class StaffCreateIn(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole  # cashier or staff


# ---------- Account ----------
class BalanceAdjustIn(BaseModel):
    amount: float = Field(gt=0)
    note: Optional[str] = None


# ---------- Meal ----------
class MealIn(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(ge=0)
    image_url: Optional[str] = None
    is_special: bool = False
    discount_percentage: float = Field(default=0, ge=0, le=100)
    is_available: bool = True


class MealOut(MealIn):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ---------- Food Item ----------
class FoodItemIn(BaseModel):
    name: str
    price: float = Field(ge=0)
    category: FoodCategory
    image_url: Optional[str] = None
    is_available: bool = True


class FoodItemOut(FoodItemIn):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ---------- Order ----------
class OrderItemIn(BaseModel):
    meal_id: Optional[int] = None
    food_item_id: Optional[int] = None
    quantity: int = Field(ge=1)


class OrderIn(BaseModel):
    order_type: OrderType
    items: List[OrderItemIn]


class OrderItemOut(BaseModel):
    id: int
    meal_id: Optional[int]
    food_item_id: Optional[int]
    quantity: int
    subtotal: float
    name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


class OrderOut(BaseModel):
    id: int
    user_id: int
    user_name: Optional[str] = None
    order_type: OrderType
    total_amount: float
    status: OrderStatus
    created_at: datetime
    approved_by: Optional[int]
    items: List[OrderItemOut] = []
    model_config = ConfigDict(from_attributes=True)


# ---------- Transaction ----------
class TransactionOut(BaseModel):
    id: int
    type: TransactionType
    amount: float
    balance_after: float
    reference_id: Optional[str]
    note: Optional[str]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


TokenOut.model_rebuild()
