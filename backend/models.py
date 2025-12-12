from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.sql import func
from database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, index=True)
    carrier = Column(String)
    amount = Column(Float)
    package_name = Column(String, nullable=True)  # For Telcel packages
    is_package = Column(Boolean, default=False)
    status = Column(String)  # success, failed, pending
    reloadly_transaction_id = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
