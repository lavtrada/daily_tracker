from datetime import date, datetime
from pydantic import BaseModel


class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    whatsapp_number: str | None = None


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    whatsapp_number: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut


class LoginRequest(BaseModel):
    email: str
    password: str


class HabitCreate(BaseModel):
    name: str
    scheduled_time: str
    question: str
    order_index: int = 0
    is_default: bool = False


class HabitResponse(BaseModel):
    id: int
    user_id: int
    name: str
    scheduled_time: str
    question: str
    order_index: int
    is_active: bool
    is_default: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DailyResponseCreate(BaseModel):
    habit_id: int
    completed: bool | None = None
    amount_spent: float | None = None


class DailyResponseOut(BaseModel):
    id: int
    habit_id: int
    user_id: int
    response_date: date
    completed: bool | None
    amount_spent: float | None
    responded_at: datetime | None
    habit: HabitResponse | None = None

    model_config = {"from_attributes": True}


class DaySummary(BaseModel):
    date: date
    total_habits: int
    completed_habits: int
    total_spent: float
    habits: list[DailyResponseOut]
    carried_over_habits: list[DailyResponseOut] = []


class MonthSummary(BaseModel):
    month: str
    avg_completion_rate: float
    total_spent: float
    daily_summaries: list[DaySummary]


class UserBasic(BaseModel):
    id: int
    username: str
    email: str
    whatsapp_number: str | None = None

    model_config = {"from_attributes": True}


class AssignRequest(BaseModel):
    user_ids: list[int]


class AssignmentOut(BaseModel):
    id: int
    user_id: int
    username: str
    created_at: datetime

    model_config = {"from_attributes": True}
