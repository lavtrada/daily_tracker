from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Habit, HabitAssignment, User
from app.schemas import AssignRequest, AssignmentOut, HabitCreate, HabitResponse, UserBasic
from app.auth import get_current_user

router = APIRouter(prefix="/api/habits", tags=["habits"])


@router.get("", response_model=list[HabitResponse])
def list_habits(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from sqlalchemy import union
    owned = db.query(Habit.id).filter(Habit.user_id == current_user.id)
    assigned = db.query(HabitAssignment.habit_id).filter(HabitAssignment.user_id == current_user.id)
    habit_ids = [r[0] for r in owned.union(assigned).all()]
    return (
        db.query(Habit)
        .filter(Habit.id.in_(habit_ids))
        .order_by(Habit.order_index)
        .all()
    )


@router.post("", response_model=HabitResponse, status_code=201)
def create_habit(
    data: HabitCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = Habit(**data.model_dump(), user_id=current_user.id)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit


@router.get("/{habit_id}", response_model=HabitResponse)
def get_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = (
        db.query(Habit)
        .filter(Habit.id == habit_id)
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found")
    assigned_ids = {a.habit_id for a in db.query(HabitAssignment).filter(HabitAssignment.user_id == current_user.id).all()}
    if habit.user_id != current_user.id and habit.id not in assigned_ids:
        raise HTTPException(403, "Not authorized")
    return habit


@router.put("/{habit_id}", response_model=HabitResponse)
def update_habit(
    habit_id: int,
    data: HabitCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = (
        db.query(Habit)
        .filter(Habit.id == habit_id, Habit.user_id == current_user.id)
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found")
    for k, v in data.model_dump().items():
        setattr(habit, k, v)
    db.commit()
    db.refresh(habit)
    return habit


@router.delete("/{habit_id}", status_code=204)
def delete_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = (
        db.query(Habit)
        .filter(Habit.id == habit_id, Habit.user_id == current_user.id)
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found")
    db.delete(habit)
    db.commit()


@router.post("/{habit_id}/assign", response_model=list[AssignmentOut])
def assign_habit(
    habit_id: int,
    data: AssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = (
        db.query(Habit)
        .filter(Habit.id == habit_id, Habit.user_id == current_user.id)
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found or not owned by you")

    existing_ids = {
        a.user_id
        for a in db.query(HabitAssignment)
        .filter(HabitAssignment.habit_id == habit_id)
        .all()
    }
    for uid in data.user_ids:
        if uid not in existing_ids:
            user = db.get(User, uid)
            if user:
                db.add(HabitAssignment(habit_id=habit_id, user_id=uid))
    db.commit()

    return _get_assignments(habit_id, db)


@router.delete("/{habit_id}/assign/{user_id}", status_code=204)
def unassign_habit(
    habit_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = (
        db.query(Habit)
        .filter(Habit.id == habit_id, Habit.user_id == current_user.id)
        .first()
    )
    if not habit:
        raise HTTPException(404, "Habit not found or not owned by you")

    assignment = (
        db.query(HabitAssignment)
        .filter(
            HabitAssignment.habit_id == habit_id,
            HabitAssignment.user_id == user_id,
        )
        .first()
    )
    if assignment:
        db.delete(assignment)
        db.commit()


@router.get("/{habit_id}/assignments", response_model=list[AssignmentOut])
def list_assignments(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    habit = db.get(Habit, habit_id)
    if not habit:
        raise HTTPException(404, "Habit not found")
    if habit.user_id != current_user.id:
        raise HTTPException(403, "Not authorized")
    return _get_assignments(habit_id, db)


def _get_assignments(habit_id: int, db: Session) -> list:
    rows = (
        db.query(HabitAssignment, User)
        .join(User, User.id == HabitAssignment.user_id)
        .filter(HabitAssignment.habit_id == habit_id)
        .all()
    )
    result = []
    for a, u in rows:
        result.append(AssignmentOut(
            id=a.id, user_id=u.id, username=u.username, created_at=a.created_at,
        ))
    return result
