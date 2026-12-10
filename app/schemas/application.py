from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class ApplicationBase(BaseModel):
    company_name: str
    job_title: str
    job_url: Optional[str] = None
    status: Optional[str] = "Applied"
    follow_up_date: Optional[date] = None
    interview_date: Optional[datetime] = None
    salary_range: Optional[str] = None
    notes: Optional[str] = None
    match_score: Optional[int] = None
    missing_skills: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationUpdate(BaseModel):
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    job_url: Optional[str] = None
    status: Optional[str] = None
    follow_up_date: Optional[date] = None
    interview_date: Optional[datetime] = None
    salary_range: Optional[str] = None
    notes: Optional[str] = None
    reminder_sent: Optional[bool] = None
    match_score: Optional[int] = None
    missing_skills: Optional[str] = None

class ApplicationResponse(ApplicationBase):
    id: int
    applied_date: date
    reminder_sent: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PDFExportRequest(BaseModel):
    doughnut_chart_base64: Optional[str] = None
    velocity_chart_base64: Optional[str] = None