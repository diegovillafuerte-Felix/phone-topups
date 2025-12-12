from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TopupRequest(BaseModel):
    phone_number: str
    carrier: str
    amount: float
    is_package: bool = False
    package_name: Optional[str] = None


class TopupResponse(BaseModel):
    success: bool
    message: str
    transaction_id: Optional[int] = None
    reloadly_transaction_id: Optional[str] = None


class TransactionOut(BaseModel):
    id: int
    phone_number: str
    carrier: str
    amount: float
    package_name: Optional[str]
    is_package: bool
    status: str
    reloadly_transaction_id: Optional[str]
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AmountMapping(BaseModel):
    display: float
    api: float


class CarrierInfo(BaseModel):
    id: str
    name: str
    logo: str
    color: str
    has_packages: bool
    amounts: list[AmountMapping]
    packages: Optional[list[dict]] = None
