import enum
from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, Numeric, DateTime, Enum, String
from sqlalchemy.orm import relationship
from ..database import Base


class TransactionType(str, enum.Enum):
    deposit = "Deposit"
    purchase = "Purchase"
    adjustment = "Adjustment"


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    type = Column(
        Enum(TransactionType, values_callable=lambda enum: [x.value for x in enum]),
        nullable=False,
    )
    amount = Column(Numeric(12, 2), nullable=False)
    balance_after = Column(Numeric(12, 2), nullable=False)
    reference_id = Column(String(80), nullable=True)
    note = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    recorded_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    account = relationship("Account", back_populates="transactions")
