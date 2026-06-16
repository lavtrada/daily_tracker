from datetime import datetime

from app.database import SessionLocal
from app.models import Habit, User
from app.auth import hash_password
from app.config import settings


def seed_defaults():
    db = SessionLocal()
    try:
        user = db.query(User).first()
        if not user:
            user = User(
                email="admin@example.com",
                username="Admin",
                hashed_password=hash_password("admin123"),
                whatsapp_number=settings.your_whatsapp_number or "",
            )
            db.add(user)
            db.flush()
            print(f"Created default user: admin@example.com / admin123")

        existing = db.query(Habit).filter(Habit.user_id == user.id).count()
        if existing > 0:
            return

        default_habits = [
            Habit(
                user_id=user.id,
                name="Wake Up",
                scheduled_time="05:37",
                question="Did you wake up at 7 AM today?",
                order_index=1,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Gym",
                scheduled_time="08:00",
                question="Did you go to the gym at 8 AM today?",
                order_index=2,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Office",
                scheduled_time="10:00",
                question="Did you reach the office by 10 AM today?",
                order_index=3,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Lunch Break",
                scheduled_time="14:00",
                question="Did you take lunch break at 2 PM today?",
                order_index=4,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Way Home",
                scheduled_time="20:00",
                question="Are you on your way home at 8 PM?",
                order_index=5,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Learning",
                scheduled_time="22:00",
                question="Did you complete your learning session at 10 PM today?",
                order_index=6,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
            Habit(
                user_id=user.id,
                name="Daily Expense",
                scheduled_time="21:00",
                question="How much money did you spend today? Reply with the amount.",
                order_index=7,
                is_default=True,
                created_at=datetime.utcnow(),
            ),
        ]
        db.add_all(default_habits)
        db.commit()
        print(f"Seeded {len(default_habits)} default habits for user {user.email}")
    finally:
        db.close()
