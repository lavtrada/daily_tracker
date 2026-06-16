from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.database import Base, engine
from app.routers import auth, dashboard, habits, responses, whatsapp_webhook
from app.seed import seed_defaults
from app.services.scheduler import add_habit_job, start_scheduler
from app.services.whatsapp import init_twilio, send_habit_reminder, send_next_pending_habit, send_whatsapp_message
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_defaults()
    twilio_ok = init_twilio()
    if twilio_ok:
        _register_habit_jobs()
        start_scheduler()
        send_next_pending_habit()
        if settings.your_whatsapp_number:
            send_whatsapp_message(
                settings.your_whatsapp_number,
                "🚀 *Daily Tracker servers are up!*\n\nBackend & frontend are running. You can now log your habits and expenses."
            )
        print("Twilio initialized & scheduler started")
    else:
        print("Twilio not configured - WhatsApp bot disabled. Set TWILIO_* env vars.")
    yield


app = FastAPI(title="Daily Tracker", version="1.0", lifespan=lifespan)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    detail = str(exc)
    if isinstance(exc, OperationalError):
        detail = "Database error. Please try again."
        if "locked" in str(exc):
            detail = "Database is busy. Please wait a moment and try again."
    return JSONResponse(
        status_code=500,
        content={"detail": detail},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(habits.router)
app.include_router(responses.router)
app.include_router(dashboard.router)
app.include_router(whatsapp_webhook.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


def _send_summary_to_all():
    from app.database import SessionLocal
    from app.models import User
    from app.services.whatsapp import send_whatsapp_message

    db = SessionLocal()
    try:
        users = db.query(User).all()
        msg = "📊 *End of Day Summary*\n\nReply 'Summary' to see your complete daily report!"
        for user in users:
            if user.whatsapp_number:
                send_whatsapp_message(user.whatsapp_number, msg)
    finally:
        db.close()


def _register_habit_jobs():
    add_habit_job(
        job_id="daily_start",
        func=send_next_pending_habit,
        hour=5,
        minute=0,
    )
    add_habit_job(
        job_id="daily_summary",
        func=_send_summary_to_all,
        hour=22,
        minute=30,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.port, reload=True)
