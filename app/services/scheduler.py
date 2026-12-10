from datetime import date, datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal
from app.models.application import JobApplication
from app.models.user import User
from app.services.email_service import send_email_alert

scheduler = BackgroundScheduler()

def check_deadlines_and_reminders():
    db = SessionLocal()
    try:
        today = date.today()
        tomorrow = datetime.utcnow() + timedelta(days=1)

        due_follow_ups = db.query(JobApplication).join(User).filter(
            JobApplication.follow_up_date <= today,
            JobApplication.reminder_sent == False,
            JobApplication.status.notin_(["Rejected", "Offered"])
        ).all()

        for app in due_follow_ups:
            subject = f"Follow-up Due: {app.company_name} ({app.job_title})"
            body = (
                f"Hi {app.owner.full_name},\n\n"
                f"You scheduled a follow-up for the '{app.job_title}' role at {app.company_name} today ({today}).\n\n"
                f"Status: {app.status}\n"
                f"Notes: {app.notes or 'No notes recorded.'}"
            )
            if send_email_alert(subject, body, recipient=app.owner.email):
                app.reminder_sent = True
                db.commit()

        upcoming_interviews = db.query(JobApplication).join(User).filter(
            JobApplication.interview_date != None,
            JobApplication.interview_date <= tomorrow,
            JobApplication.interview_date >= datetime.utcnow(),
            JobApplication.status == "Interviewing"
        ).all()

        for app in upcoming_interviews:
            subject = f"Upcoming Interview: {app.company_name}"
            body = (
                f"Hi {app.owner.full_name},\n\n"
                f"You have an interview scheduled for '{app.job_title}' with {app.company_name} on {app.interview_date}.\n\n"
                f"Notes: {app.notes or 'None'}"
            )
            send_email_alert(subject, body, recipient=app.owner.email)
    finally:
        db.close()

def start_scheduler():
    scheduler.add_job(check_deadlines_and_reminders, "interval", minutes=60)
    scheduler.start()

def stop_scheduler():
    scheduler.shutdown()