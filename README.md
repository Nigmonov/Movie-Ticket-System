# 🎬 Movie Ticket System API

FastAPI + PostgreSQL + SQLAlchemy bilan qurilgan kino chipta bron qilish tizimi.

## Arxitektura

```
Client → API Gateway (FastAPI) → Services → PostgreSQL
                                          ↘ Redis (Cache, kelajakda)
```

## Texnologiyalar

| Texnologiya | Maqsad |
|---|---|
| FastAPI | REST API framework |
| SQLAlchemy 2.0 | ORM + Pessimistic Lock (SELECT FOR UPDATE) |
| PostgreSQL | ACID transactions, Isolation levels |
| Alembic | DB migrations |
| JWT (python-jose) | Authentication |
| bcrypt | Parol hashing |

## ACID va Locking

- **Pessimistic Lock** → `SELECT FOR UPDATE` orqali o'rindiq bron qilishda race condition oldini olish
- **ACID** → To'lov transaksiyasi atomik: payment + booking status + seat status — barchasi yoki hech biri
- **Lock expiry** → 10 daqiqadan so'ng qulflanmagan o'rindiq avtomatik bo'shatiladi

## O'rnatish

### 1. Virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

### 2. PostgreSQL sozlash

```bash
createdb movie_ticket_db
```

### 3. .env fayli

```bash
cp .env.example .env
# .env faylni o'z ma'lumotlaringiz bilan to'ldiring
```

### 4. Ishga tushirish

```bash
uvicorn main:app --reload
```

API: http://localhost:8000  
Swagger UI: http://localhost:8000/docs  
ReDoc: http://localhost:8000/redoc

## API Endpointlar

### Auth
| Method | URL | Tavsif |
|---|---|---|
| POST | `/api/v1/auth/register` | Ro'yxatdan o'tish |
| POST | `/api/v1/auth/login` | Kirish (JWT token olish) |

### Movies
| Method | URL | Tavsif |
|---|---|---|
| GET | `/api/v1/movies/` | Barcha kinolar |
| GET | `/api/v1/movies/{id}` | Bitta kino |
| POST | `/api/v1/movies/` | Kino qo'shish (auth kerak) |
| GET | `/api/v1/movies/{id}/showtimes` | Seans vaqtlari |
| POST | `/api/v1/movies/showtimes` | Seans qo'shish (auth kerak) |
| GET | `/api/v1/movies/showtimes/{id}/seats` | O'rindiqlar |

### Bookings
| Method | URL | Tavsif |
|---|---|---|
| POST | `/api/v1/bookings/` | O'rindiq band qilish |
| GET | `/api/v1/bookings/` | Mening bronlarim |
| GET | `/api/v1/bookings/{id}` | Bitta bron |
| DELETE | `/api/v1/bookings/{id}` | Bekor qilish |
| POST | `/api/v1/bookings/{id}/pay` | To'lov qilish |

## Namuna so'rovlar

```bash
# Ro'yxatdan o'tish
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Ali Karimov","email":"ali@test.com","password":"secret123"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ali@test.com","password":"secret123"}'

# Kinolar ro'yxati
curl http://localhost:8000/api/v1/movies/
```

## Loyiha tuzilmasi

```
movie_ticket_api/
├── main.py                  # FastAPI app
├── requirements.txt
├── .env.example
└── app/
    ├── api/v1/endpoints/
    │   ├── auth.py          # Ro'yxat, login
    │   ├── movies.py        # Kinolar, seanslar, o'rindiqlar
    │   └── bookings.py      # Bron + to'lov (Pessimistic Lock)
    ├── core/
    │   ├── config.py        # Settings
    │   └── security.py      # JWT, bcrypt
    ├── db/
    │   └── session.py       # SQLAlchemy engine
    ├── models/
    │   ├── user.py
    │   ├── movie.py
    │   ├── showtime.py      # Showtime + Seat (is_locked, locked_until)
    │   └── booking.py       # Booking + Payment (ACID)
    └── schemas/
        ├── user.py          # Pydantic schemas
        ├── movie.py
        └── booking.py
```
