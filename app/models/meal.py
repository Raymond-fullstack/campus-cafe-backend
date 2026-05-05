from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, Text
from ..database import Base


class Meal(Base):
    __tablename__ = "meals"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    image_url = Column(String(500), nullable=True)
    is_special = Column(Boolean, default=False, nullable=False)
    discount_percentage = Column(Numeric(5, 2), default=0, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
