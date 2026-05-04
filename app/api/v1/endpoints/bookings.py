from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from datetime import datetime, timedelta
import uuid

from app.db.session import get_db
from app.models.booking import Booking, Payment, BookingStatus, PaymentStatus
from app.models.showtime import Seat, Showtime
from app.schemas.booking import BookingCreate, BookingOut, PaymentCreate, PaymentOut
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter(prefix="/bookings", tags=["Bookings"])

LOCK_DURATION_MINUTES = 10  # O'rindiq 10 daqiqa uchun qulflangan


@router.post("/", response_model=BookingOut, status_code=201)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    O'rindiq band qilish — Pessimistic Lock (SELECT FOR UPDATE) ishlatiladi.
    Bu bir vaqtda bir nechta foydalanuvchi bir o'rindiqni olishini oldini oladi.
    """
    # PESSIMISTIC LOCK: boshqa transaksiya bu qatorni o'zgartirolmaydi
    seat = (
        db.execute(
            select(Seat).where(Seat.id == payload.seat_id).with_for_update()
        ).scalar_one_or_none()
    )

    if not seat:
        raise HTTPException(status_code=404, detail="O'rindiq topilmadi")

    if seat.is_booked:
        raise HTTPException(status_code=409, detail="Bu o'rindiq allaqachon band qilingan")

    # Lock muddati tugaganmi tekshirish
    now = datetime.utcnow()
    if seat.is_locked and seat.locked_until and seat.locked_until > now:
        raise HTTPException(
            status_code=409,
            detail=f"Bu o'rindiq vaqtincha qulflangan. {seat.locked_until.strftime('%H:%M')} gacha kuting",
        )

    # Showtime narxini olish
    showtime = db.query(Showtime).filter(Showtime.id == seat.showtime_id).first()

    # O'rindiqni qufllash
    seat.is_locked = True
    seat.locked_until = now + timedelta(minutes=LOCK_DURATION_MINUTES)

    # Booking yaratish
    booking = Booking(
        user_id=current_user.id,
        seat_id=seat.id,
        status=BookingStatus.PENDING,
        total_price=showtime.price,
    )
    db.add(booking)

    # Mavjud o'rindiqlar sonini kamaytirish
    showtime.available_seats -= 1

    db.commit()
    db.refresh(booking)
    return booking


@router.get("/", response_model=List[BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Booking).filter(Booking.user_id == current_user.id).all()


@router.get("/{booking_id}", response_model=BookingOut)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id,
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Bron topilmadi")
    return booking


@router.delete("/{booking_id}", status_code=204)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id,
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Bron topilmadi")
    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Bron allaqachon bekor qilingan")

    booking.status = BookingStatus.CANCELLED

    # O'rindiqni bo'shatish
    seat = db.query(Seat).filter(Seat.id == booking.seat_id).first()
    seat.is_booked = False
    seat.is_locked = False
    seat.locked_until = None

    showtime = db.query(Showtime).filter(Showtime.id == seat.showtime_id).first()
    showtime.available_seats += 1

    db.commit()


# ============ PAYMENT ============

@router.post("/{booking_id}/pay", response_model=PaymentOut)
def pay_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    To'lov qilish — ACID kafolati bilan.
    Muvaffaqiyatli bo'lsa booking CONFIRMED, seat is_booked=True bo'ladi.
    """
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id,
    ).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Bron topilmadi")
    if booking.status != BookingStatus.PENDING:
        raise HTTPException(status_code=400, detail="Faqat PENDING bronlar to'lanishi mumkin")

    # Lock muddati tekshirish
    seat = db.query(Seat).filter(Seat.id == booking.seat_id).first()
    if seat.locked_until and seat.locked_until < datetime.utcnow():
        booking.status = BookingStatus.CANCELLED
        seat.is_locked = False
        db.commit()
        raise HTTPException(status_code=400, detail="Bron muddati o'tdi, qayta urinib ko'ring")

    # To'lovni simulatsiya qilish (real loyihada payment gateway bo'ladi)
    payment = Payment(
        booking_id=booking.id,
        amount=booking.total_price,
        status=PaymentStatus.PAID,
        transaction_id=str(uuid.uuid4()),
        paid_at=datetime.utcnow(),
    )
    db.add(payment)

    # ACID: barchasi yoki hech biri
    booking.status = BookingStatus.CONFIRMED
    seat.is_booked = True
    seat.is_locked = False
    seat.locked_until = None

    db.commit()
    db.refresh(payment)
    return payment
