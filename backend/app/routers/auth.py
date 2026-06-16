from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Habit, HabitAssignment, User
from app.schemas import UserCreate, UserOut, Token, LoginRequest
from app.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _send_welcome(user: User):
    from app.services.whatsapp import send_whatsapp_message, send_next_pending_habit, init_twilio
    if not user.whatsapp_number:
        return
    init_twilio()
    send_whatsapp_message(
        user.whatsapp_number,
        f"👋 *Welcome to Daily Tracker, {user.username}!*\n\n"
        "You'll now receive habit reminders here.\n\n"
        "Reply with:\n"
        "• *Yes* / *No* - to respond to habit reminders\n"
        "• *Spent <amount>* - to log daily expense\n"
        "• *Summary* - to see today's report\n"
        "• *Start* - to begin today's habit sequence"
    )
    send_next_pending_habit(user.id)


@router.post("/register", response_model=Token, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        whatsapp_number=data.whatsapp_number,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    default_habits = db.query(Habit).filter(Habit.is_default == True).all()
    for h in default_habits:
        existing = db.query(HabitAssignment).filter(
            HabitAssignment.habit_id == h.id,
            HabitAssignment.user_id == user.id,
        ).first()
        if not existing:
            db.add(HabitAssignment(habit_id=h.id, user_id=user.id))
    db.commit()

    _send_welcome(user)

    token = create_access_token(user.id)
    return Token(access_token=token, token_type="bearer", user=UserOut.model_validate(user))


@router.post("/login", response_model=Token)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id)
    return Token(access_token=token, token_type="bearer", user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/users", response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(User).order_by(User.username).all()
