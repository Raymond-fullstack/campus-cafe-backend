import enum
from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, Numeric, DateTime, Enum
from sqlalchemy.orm import relationship
from ..database import Base


class OrderType(str, enum.Enum):
    plate = "plate"
    custom = "custom"


class OrderStatus(str, enum.Enum):
    pending = "Pending"
    approved = "Approved"
    rejected = "Rejected"


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    order_type = Column(
        Enum(OrderType, values_callable=lambda enum: [x.value for x in enum]),
        nullable=False,
    )
    total_amount = Column(Numeric(12, 2), nullable=False, default=0)
    status = Column(
        Enum(OrderStatus, values_callable=lambda enum: [x.value for x in enum]),
        nullable=False,
        default=OrderStatus.pending,
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    user = relationship("User", back_populates="orders", foreign_keys=[user_id])
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    meal_id = Column(Integer, ForeignKey("meals.id"), nullable=True)
    food_item_id = Column(Integer, ForeignKey("food_items.id"), nullable=True)
    quantity = Column(Integer, nullable=False, default=1)
    subtotal = Column(Numeric(12, 2), nullable=False, default=0)

    order = relationship("Order", back_populates="items")
    meal = relationship("Meal")
    food_item = relationship("FoodItem")
