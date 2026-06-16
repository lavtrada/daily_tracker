from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DailyResponse, Habit, User
from app.schemas import DailyResponseOut, DaySummary, MonthSummary
from app.auth import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/today", response_model=DaySummary)
def today_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _day_summary(date.today(), current_user.id, db)


@router.get("/day", response_model=DaySummary)
def day_summary(
    d: date = Query(default_factory=date.today),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _day_summary(d, current_user.id, db)


@router.get("/month", response_model=MonthSummary)
def month_summary(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.services.whatsapp import get_habit_ids_for_user
    habit_ids = get_habit_ids_for_user(current_user.id, db)
    habits = (
        db.query(Habit)
        .filter(Habit.id.in_(habit_ids))
        .order_by(Habit.order_index)
        .all()
    )
    total_spent = 0.0
    total_completed = 0
    total_habits_possible = 0
    daily_summaries = []

    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    current = start_date
    while current < end_date:
        ds = _day_summary(current, current_user.id, db, habits)
        daily_summaries.append(ds)
        total_spent += ds.total_spent
        if ds.total_habits > 0:
            total_completed += ds.completed_habits
            total_habits_possible += ds.total_habits
        current += timedelta(days=1)

    avg_completion = round((total_completed / total_habits_possible * 100), 1) if total_habits_possible > 0 else 0

    return MonthSummary(
        month=f"{year}-{month:02d}",
        avg_completion_rate=avg_completion,
        total_spent=round(total_spent, 2),
        daily_summaries=daily_summaries,
    )


def _get_carried_over_habits(d: date, user_id: int, db: Session):
    """Find habits where yesterday's response was marked not completed."""
    from app.services.whatsapp import get_habit_ids_for_user
    yesterday = d - timedelta(days=1)
    today_responded_ids = {
        r.habit_id
        for r in db.query(DailyResponse).filter(
            DailyResponse.response_date == d,
            DailyResponse.user_id == user_id,
        ).all()
    }
    yesterday_responses = {
        r.habit_id: r
        for r in db.query(DailyResponse).filter(
            DailyResponse.response_date == yesterday,
            DailyResponse.user_id == user_id,
        ).all()
    }
    habit_ids = get_habit_ids_for_user(user_id, db)
    habits = (
        db.query(Habit)
        .filter(Habit.id.in_(habit_ids), Habit.is_active == True)
        .all()
    )
    carried = []
    for h in habits:
        if h.id in today_responded_ids:
            continue
        yr = yesterday_responses.get(h.id)
        if yr is not None and yr.completed == False:
            carried.append(
                DailyResponseOut(
                    id=0,
                    habit_id=h.id,
                    user_id=user_id,
                    response_date=d,
                    completed=None,
                    amount_spent=None,
                    responded_at=None,
                    habit=h,
                )
            )
    return carried


def _day_summary(d: date, user_id: int, db: Session, habits: list[Habit] | None = None):
    if habits is None:
        from app.services.whatsapp import get_habit_ids_for_user
        habit_ids = get_habit_ids_for_user(user_id, db)
        habits = (
            db.query(Habit)
            .filter(Habit.id.in_(habit_ids))
            .order_by(Habit.order_index)
            .all()
        )
    responses = (
        db.query(DailyResponse)
        .filter(
            DailyResponse.response_date == d,
            DailyResponse.user_id == user_id,
        )
        .all()
    )
    resp_map = {r.habit_id: r for r in responses}

    total_spent = sum((r.amount_spent or 0) for r in responses)
    completed_count = sum(1 for r in responses if r.completed)
    total_active = len([h for h in habits if h.is_active])

    habit_details = []
    for h in habits:
        r = resp_map.get(h.id)
        habit_details.append(
            DailyResponse(
                id=r.id if r else 0,
                habit_id=h.id,
                user_id=user_id,
                response_date=d,
                completed=r.completed if r else None,
                amount_spent=r.amount_spent if r else None,
                responded_at=r.responded_at if r else None,
                habit=h,
            )
        )

    carried_over = _get_carried_over_habits(d, user_id, db)

    return DaySummary(
        date=d,
        total_habits=total_active,
        completed_habits=completed_count,
        total_spent=round(total_spent, 2),
        habits=habit_details,
        carried_over_habits=carried_over,
    )
