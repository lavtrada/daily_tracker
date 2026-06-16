from twilio.rest import Client

from app.config import settings

twilio_client: Client | None = None


def init_twilio():
    global twilio_client
    if settings.twilio_account_sid and settings.twilio_auth_token:
        twilio_client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        return True
    return False


def send_whatsapp_message(to: str, body: str) -> bool:
    if not twilio_client:
        return False
    try:
        twilio_client.messages.create(
            body=body,
            from_=f"whatsapp:{settings.twilio_whatsapp_number}",
            to=f"whatsapp:{to}",
        )
        return True
    except Exception as e:
        print(f"Failed to send WhatsApp message: {e}")
        return False


def send_habit_reminder(habit_name: str, question: str, scheduled_time: str, to: str):
    if not to:
        print("No WhatsApp number configured")
        return
    body = (
        f"⏰ *Reminder: {habit_name}* ({scheduled_time})\n\n"
        f"{question}\n\n"
        f"Reply with:\n"
        f"✅ *Yes* - if completed\n"
        f"❌ *No* - if not completed\n"
        f"💰 *Spent <amount>* - to log expense (e.g., 'Spent 500')"
    )
    send_whatsapp_message(to, body)


def _get_carried_over_habits_today(user_id: int, db) -> list:
    from app.models import Habit, DailyResponse
    from datetime import date, timedelta

    yesterday = date.today() - timedelta(days=1)
    today_responded_ids = {
        r.habit_id
        for r in db.query(DailyResponse).filter(
            DailyResponse.response_date == date.today(),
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
            carried.append(h)
    return carried


def get_habit_ids_for_user(user_id: int, db) -> list[int]:
    from app.models import Habit, HabitAssignment

    owned = (
        db.query(Habit.id)
        .filter(Habit.user_id == user_id, Habit.is_active == True)
        .all()
    )
    assigned = (
        db.query(HabitAssignment.habit_id)
        .filter(HabitAssignment.user_id == user_id)
        .join(Habit, Habit.id == HabitAssignment.habit_id)
        .filter(Habit.is_active == True)
        .all()
    )
    owned_ids = [h.id for h in owned]
    assigned_ids = [a.habit_id for a in assigned]
    return list(set(owned_ids + assigned_ids))


def send_next_pending_habit(user_id: int | None = None):
    from app.database import SessionLocal
    from app.models import Habit, DailyResponse, User
    from datetime import date

    db = SessionLocal()
    try:
        users = db.query(User).all()
        if user_id is not None:
            users = [u for u in users if u.id == user_id]
        today = date.today()
        for user in users:
            if not user.whatsapp_number:
                continue

            habit_ids = get_habit_ids_for_user(user.id, db)
            if not habit_ids:
                continue

            # Check for carry-over tasks from yesterday
            carried_over = _get_carried_over_habits_today(user.id, db)
            carry_msg = ""
            if carried_over:
                names = "\n".join(f"• {h.name}" for h in carried_over[:5])
                carry_msg = (
                    f"⚠️ *Unfinished tasks from yesterday*\n"
                    f"{names}\n\n"
                    f"You can still complete them today!\n"
                    f"Reply *Yes* for each when prompted.\n\n---\n"
                )

            responded_ids = [
                r.habit_id
                for r in db.query(DailyResponse)
                .filter(
                    DailyResponse.response_date == today,
                    DailyResponse.user_id == user.id,
                )
                .all()
            ]
            query = db.query(Habit).filter(
                Habit.id.in_(habit_ids), Habit.is_active == True
            )
            if responded_ids:
                query = query.filter(~Habit.id.in_(responded_ids))
            next_habit = query.order_by(Habit.order_index).first()
            if next_habit:
                if "expense" in next_habit.name.lower():
                    body = (
                        f"💰 *{next_habit.name}*\n\n"
                        f"{next_habit.question}\n\n"
                        f"Reply: *Spent <amount>* (e.g., 'Spent 500')"
                    )
                else:
                    body = (
                        f"⏰ *Reminder: {next_habit.name}* ({next_habit.scheduled_time})\n\n"
                        f"{next_habit.question}\n\n"
                        f"Reply with:\n"
                        f"✅ *Yes* - if completed\n"
                        f"❌ *No* - if not completed"
                    )
                send_whatsapp_message(user.whatsapp_number, carry_msg + body)
            elif carried_over:
                send_whatsapp_message(user.whatsapp_number, carry_msg)
    finally:
        db.close()


def get_next_pending_question(user_id: int, db=None) -> str | None:
    from app.database import SessionLocal
    from app.models import Habit, DailyResponse
    from datetime import date

    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True
    try:
        today = date.today()
        habit_ids = get_habit_ids_for_user(user_id, db)
        if not habit_ids:
            return None
        responded_ids = [
            r.habit_id
            for r in db.query(DailyResponse)
            .filter(
                DailyResponse.response_date == today,
                DailyResponse.user_id == user_id,
            )
            .all()
        ]
        query = db.query(Habit).filter(
            Habit.id.in_(habit_ids),
            Habit.is_active == True,
            ~Habit.name.ilike("%expense%"),
        )
        if responded_ids:
            query = query.filter(~Habit.id.in_(responded_ids))
        next_habit = query.order_by(Habit.order_index).first()
        if next_habit:
            return (
                f"⏰ *{next_habit.name}* ({next_habit.scheduled_time})\n\n"
                f"{next_habit.question}\n\n"
                f"Reply with:\n"
                f"✅ *Yes* - if completed\n"
                f"❌ *No* - if not completed"
            )
        return None
    finally:
        if close_db:
            db.close()
