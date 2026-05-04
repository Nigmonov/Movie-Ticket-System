from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base


class Showtime(Base):
    __tablename__ = "showtimes"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    hall = Column(String(50), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    price = Column(Float, nullable=False)
    total_seats = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)

    movie = relationship("Movie", back_populates="showtimes")
    seats = relationship("Seat", back_populates="showtime")


class Seat(Base):
    __tablename__ = "seats"

    id = Column(Integer, primary_key=True, index=True)
    showtime_id = Column(Integer, ForeignKey("showtimes.id"), nullable=False)
    row = Column(String(5), nullable=False)        # "A", "B", ...
    number = Column(Integer, nullable=False)        # 1, 2, 3, ...
    is_booked = Column(Boolean, default=False)
    is_locked = Column(Boolean, default=False)      # Pessimistic lock uchun
    locked_until = Column(DateTime, nullable=True)  # Lock expiry

    showtime = relationship("Showtime", back_populates="seats")
    booking = relationship("Booking", back_populates="seat", uselist=False)
