from datetime import datetime, date, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    company_name = Column(String(100), nullable=False, index=True)
    job_title = Column(String(100), nullable=False)
    job_url = Column(String(255), nullable=True)
    status = Column(String(50), default="Applied", index=True)
    applied_date = Column(Date, default=date.today)
    follow_up_date = Column(Date, nullable=True)
    interview_date = Column(DateTime, nullable=True)
    salary_range = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    reminder_sent = Column(Boolean, default=False)
    match_score = Column(Integer, nullable=True)
    missing_skills = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    owner = relationship("User", back_populates="applications")