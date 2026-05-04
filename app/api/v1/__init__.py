from fastapi import APIRouter
from app.api.v1.endpoints import auth, movies, bookings

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(movies.router)
api_router.include_router(bookings.router)
