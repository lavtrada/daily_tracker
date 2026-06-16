from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DailyResponse, Habit, User
from app.schemas import DailyResponseCreate, DailyResponseOut
from app.auth import get_current_user

router = APIRouter(prefix="/api/responses", tags=["responses"])


@router.get("", response_model=list[DailyResponseOut])
def list_responses(
    response_date: date | None = None,
    habit_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(DailyResponse).filter(DailyResponse.user_id == current_user.id)
    if response_date:
        q = q.filter(DailyResponse.response_date == response_date)
    if habit_id:
        q = q.filter(DailyResponse.habit_id == habit_id)
    return q.order_by(DailyResponse.response_date.desc(), DailyResponse.habit_id).all()


@router.post("", response_model=DailyResponseOut, status_code=201)
def create_response(
    data: DailyResponseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.services.whatsapp import get_habit_ids_for_user
    habit_ids = get_habit_ids_for_user(current_user.id, db)
    habit = (
        db.query(Habit)
        .filter(Habit.id == data.habit_id, Habit.id.in_(habit_ids))
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found")

    today = date.today()
    existing = (
        db.query(DailyResponse)
        .filter(
            DailyResponse.habit_id == data.habit_id,
            DailyResponse.response_date == today,
            DailyResponse.user_id == current_user.id,
        )
        .first()
    )
    if existing:
        existing.completed = data.completed
        existing.amount_spent = data.amount_spent
        existing.responded_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing

    resp = DailyResponse(
        habit_id=data.habit_id,
        user_id=current_user.id,
        response_date=today,
        completed=data.completed,
        amount_spent=data.amount_spent,
        responded_at=datetime.utcnow(),
    )
    db.add(resp)
    db.commit()
    db.refresh(resp)
    return resp
