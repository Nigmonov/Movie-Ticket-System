from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import api_router
from app.db.session import engine, Base

# Barcha modellarni import qilish (Alembic uchun ham kerak)
from app.models import user, movie, showtime, booking  # noqa

app = FastAPI(
    title="Movie Ticket System API",
    description="Kino chipta bron qilish tizimi — FastAPI + PostgreSQL + ACID + Pessimistic Lock",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.on_event("startup")
def on_startup():
    # Development uchun: jadvallarni avtomatik yaratish
    Base.metadata.create_all(bind=engine)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "app": "Movie Ticket System"}
