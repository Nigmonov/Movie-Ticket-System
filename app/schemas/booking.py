from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.booking import BookingStatus, PaymentStatus


class BookingCreate(BaseModel):
    seat_id: int


class BookingOut(BaseModel):
    id: int
    user_id: int
    seat_id: int
    status: BookingStatus
    total_price: float
    created_at: datetime

    model_config = {"from_attributes": True}


class PaymentCreate(BaseModel):
    booking_id: int


class PaymentOut(BaseModel):
    id: int
    booking_id: int
    amount: float
    status: PaymentStatus
    transaction_id: Optional[str]
    paid_at: Optional[datetime]

    model_config = {"from_attributes": True}
