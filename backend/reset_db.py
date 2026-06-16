from app.database import Base, engine
from app.models import User, Habit, HabitAssignment, DailyResponse

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
print("Database reset successfully")
