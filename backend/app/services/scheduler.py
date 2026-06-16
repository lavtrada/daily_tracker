from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()


def start_scheduler():
    if not scheduler.running:
        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)


def add_habit_job(job_id: str, func, hour: int, minute: int, args: list | None = None):
    scheduler.add_job(
        func,
        trigger="cron",
        hour=hour,
        minute=minute,
        id=job_id,
        args=args or [],
        replace_existing=True,
    )
