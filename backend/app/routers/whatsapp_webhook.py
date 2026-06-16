import re
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DailyResponse, Habit, User
from app.services.whatsapp import send_next_pending_habit, get_next_pending_question, send_whatsapp_message

router = APIRouter(prefix="/api/whatsapp", tags=["whatsapp"])


def _respond(msg: str, user_id: int, db: Session) -> str:
    next_q = get_next_pending_question(user_id, db)
    if next_q:
        msg += "\n\n---\n" + next_q
    return _twiml_response(msg)


@router.post("/webhook")
async def whatsapp_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    form = await request.form()
    body = form.get("Body", "").strip().lower()
    from_number = form.get("From", "").replace("whatsapp:", "")

    print(f"WhatsApp message from {from_number}: {body}")

    user = db.query(User).filter(User.whatsapp_number == from_number).first()
    if not user:
        return _twiml_response(
            "You are not registered. Please sign up on the website first with your WhatsApp number."
        )

    today = date.today()
    habits = (
        db.query(Habit)
        .filter(Habit.user_id == user.id)
        .order_by(Habit.order_index)
        .all()
    )

    amount_match = re.match(r"spent\s*(\d+\.?\d*)", body)
    if amount_match:
        amount = float(amount_match.group(1))
        expense_habit = (
            db.query(Habit)
            .filter(Habit.name.ilike("%expense%"), Habit.user_id == user.id)
            .first()
        )
        if expense_habit:
            existing = (
                db.query(DailyResponse)
                .filter(
                    DailyResponse.habit_id == expense_habit.id,
                    DailyResponse.user_id == user.id,
                    DailyResponse.response_date == today,
                )
                .first()
            )
            if existing:
                existing.amount_spent = amount
                existing.responded_at = datetime.utcnow()
            else:
                resp = DailyResponse(
                    habit_id=expense_habit.id,
                    user_id=user.id,
                    response_date=today,
                    amount_spent=amount,
                    responded_at=datetime.utcnow(),
                )
                db.add(resp)
            db.commit()
            return _respond(f"Logged expense: ₹{amount} for today ✅", user.id, db)

    is_yes = body in ("yes", "y", "✅", "done", "completed", "1")
    is_no = body in ("no", "n", "❌", "not done", "0")

    if is_yes or is_no:
        completed = is_yes

        responded_habit_ids = [
            r.habit_id
            for r in db.query(DailyResponse)
            .filter(
                DailyResponse.response_date == today,
                DailyResponse.user_id == user.id,
            )
            .all()
        ]

        for h in habits:
            if h.id not in responded_habit_ids and h.is_active:
                if not ("expense" in h.name.lower()):
                    resp = DailyResponse(
                        habit_id=h.id,
                        user_id=user.id,
                        response_date=today,
                        completed=completed,
                        responded_at=datetime.utcnow(),
                    )
                    db.add(resp)
                    db.commit()
                    if completed:
                        return _respond(f"✅ Great! '{h.name}' marked as done!", user.id, db)
                    else:
                        return _respond(f"❌ Noted! '{h.name}' marked as not completed.", user.id, db)

        done_msg = "🎉 All habits responded for today! Well done!"
        return _respond(done_msg, user.id, db)

    if body in ("status", "summary", "report"):
        responses = (
            db.query(DailyResponse)
            .filter(
                DailyResponse.response_date == today,
                DailyResponse.user_id == user.id,
            )
            .all()
        )
        resp_map = {r.habit_id: r for r in responses}
        msg = "*📋 Today's Summary*\n\n"
        completed_count = 0
        total_spent = 0
        for h in habits:
            r = resp_map.get(h.id)
            if r:
                status = "✅" if r.completed else "❌"
                if "expense" in h.name.lower() and r.amount_spent is not None:
                    status += f" (₹{r.amount_spent})"
                    total_spent += r.amount_spent
                if r.completed is not None:
                    completed_count += 1
                msg += f"{status} {h.name} ({h.scheduled_time})\n"
            else:
                msg += f"⏳ {h.name} ({h.scheduled_time}) - Pending\n"

        msg += f"\n*Completed:* {completed_count}/{len(habits)}"
        if total_spent > 0:
            msg += f"\n*Total Spent:* ₹{total_spent}"
        return _respond(msg, user.id, db)

    if body in ("start", "begin", "hello", "hi", "join", "help", "menu"):
        first_q = get_next_pending_question(user.id, db)
        if first_q:
            return _twiml_response(
                f"👋 Welcome! Let's get started.\n\n---\n{first_q}"
            )
        return _twiml_response(
            "👋 Welcome! You have no pending tasks today. 🎉\n\n"
            "Reply *Summary* to see today's report."
        )

    # Any other message — start the queue or show help
    first_q = get_next_pending_question(user.id, db)
    if first_q:
        return _twiml_response(
            f"Hi! 👋\n\n---\n{first_q}"
        )
    return _twiml_response(
        "Hi! 👋\n\nI'm your Daily Tracker bot.\n"
        "Reply with:\n"
        "• *Yes* / *No* - to respond to habit reminders\n"
        "• *Spent <amount>* - to log daily expense (e.g., 'Spent 500')\n"
        "• *Summary* - to see today's report\n"
        "• *Start* - to begin today's habit sequence"
    )


class SendMessageRequest(BaseModel):
    user_id: int
    message: str


@router.post("/send")
def send_message(data: SendMessageRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user or not user.whatsapp_number:
        raise HTTPException(404, "User not found or no WhatsApp number")
    ok = send_whatsapp_message(user.whatsapp_number, data.message)
    return {"sent": ok, "to": user.whatsapp_number}


@router.post("/trigger")
def trigger_pending(user_id: int | None = None):
    """Send next pending habit to a specific user (or all users if user_id is null)."""
    send_next_pending_habit(user_id)
    return {"sent": True}


@router.get("/users")
def list_whatsapp_users(db: Session = Depends(get_db)):
    users = db.query(User).filter(User.whatsapp_number.isnot(None)).all()
    return [
        {"id": u.id, "username": u.username, "whatsapp_number": u.whatsapp_number}
        for u in users
    ]


@router.get("/test")
def test_whatsapp(db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user or not user.whatsapp_number:
        return {"sent": False, "error": "No users with WhatsApp number found"}
    ok = send_whatsapp_message(
        user.whatsapp_number,
        "🔔 *Test Notification*\n\nYour Daily Tracker WhatsApp bot is working! 🎉\n\nYou can now reply with:\n• *Yes* / *No* - to respond to habits\n• *Spent <amount>* - to log expense\n• *Summary* - to see today's report"
    )
    return {"sent": ok}


def _twiml_response(message: str) -> str:
    import xml.etree.ElementTree as ET
    from fastapi.responses import Response

    response = ET.Element("Response")
    msg = ET.SubElement(response, "Message")
    msg.text = message
    xml_str = ET.tostring(response, encoding="unicode", xml_declaration=False)
    return Response(content=f'<?xml version="1.0" encoding="UTF-8"?>{xml_str}', media_type="text/xml")
