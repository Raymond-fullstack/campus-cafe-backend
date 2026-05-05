import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, Enum
from ..database import Base


class FoodCategory(str, enum.Enum):
    carb = "Carb"
    protein = "Protein"
    vegetable = "Vegetable"
    extra = "Extra"


class FoodItem(Base):
    __tablename__ = "food_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    category = Column(
        Enum(FoodCategory, values_callable=lambda enum: [x.value for x in enum]),
        nullable=False,
    )
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
