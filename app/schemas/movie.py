from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MovieCreate(BaseModel):
    title: str
    description: Optional[str] = None
    genre: Optional[str] = None
    duration_minutes: int
    rating: float = 0.0
    poster_url: Optional[str] = None


class MovieOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    genre: Optional[str]
    duration_minutes: int
    rating: float
    poster_url: Optional[str]

    model_config = {"from_attributes": True}


class ShowtimeCreate(BaseModel):
    movie_id: int
    hall: str
    start_time: datetime
    end_time: datetime
    price: float
    total_seats: int


class ShowtimeOut(BaseModel):
    id: int
    movie_id: int
    hall: str
    start_time: datetime
    end_time: datetime
    price: float
    total_seats: int
    available_seats: int

    model_config = {"from_attributes": True}


class SeatOut(BaseModel):
    id: int
    row: str
    number: int
    is_booked: bool
    is_locked: bool

    model_config = {"from_attributes": True}
