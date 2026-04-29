from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth
from app.routers import users, questions, sessions
from app.database import SessionLocal
from app.seeds.questions_seed import seed_questions

app = FastAPI(title="MirrorMode API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(questions.router)
app.include_router(sessions.router)


@app.on_event("startup")
async def seed_default_questions() -> None:
    """Seed default interview questions if the table is empty."""
    db = SessionLocal()
    try:
        seed_questions(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok", "message": "MirrorMode backend is running"}