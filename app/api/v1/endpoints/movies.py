from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.movie import Movie
from app.models.showtime import Showtime, Seat
from app.schemas.movie import MovieCreate, MovieOut, ShowtimeCreate, ShowtimeOut, SeatOut
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get("/", response_model=List[MovieOut])
def list_movies(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return db.query(Movie).offset(skip).limit(limit).all()


@router.get("/{movie_id}", response_model=MovieOut)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Kino topilmadi")
    return movie


@router.post("/", response_model=MovieOut, status_code=201)
def create_movie(
    payload: MovieCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    movie = Movie(**payload.model_dump())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


@router.get("/{movie_id}/showtimes", response_model=List[ShowtimeOut])
def get_showtimes(movie_id: int, db: Session = Depends(get_db)):
    showtimes = db.query(Showtime).filter(Showtime.movie_id == movie_id).all()
    return showtimes


@router.post("/showtimes", response_model=ShowtimeOut, status_code=201)
def create_showtime(
    payload: ShowtimeCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    showtime = Showtime(**payload.model_dump(), available_seats=payload.total_seats)
    db.add(showtime)
    db.flush()

    # O'rindiqlarni avtomatik yaratish
    rows = "ABCDEFGHIJ"
    seats_per_row = payload.total_seats // len(rows) or 1
    for row in rows:
        for num in range(1, seats_per_row + 1):
            db.add(Seat(showtime_id=showtime.id, row=row, number=num))

    db.commit()
    db.refresh(showtime)
    return showtime


@router.get("/showtimes/{showtime_id}/seats", response_model=List[SeatOut])
def get_seats(showtime_id: int, db: Session = Depends(get_db)):
    seats = db.query(Seat).filter(Seat.showtime_id == showtime_id).all()
    return seats
