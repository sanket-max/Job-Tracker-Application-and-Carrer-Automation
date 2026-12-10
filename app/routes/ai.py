from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.application import JobApplication
from app.auth import get_current_user
from app.schemas.ai import ParseJDRequest, FollowUpRequest
from app.services.ai_service import (
    parse_job_description,
    generate_followup_email,
    extract_text_from_file,
    analyze_resume_match
)

router = APIRouter(prefix="/ai", tags=["AI Features"])

@router.post("/parse-jd")
def ai_parse_job_description(
    payload: ParseJDRequest,
    current_user: User = Depends(get_current_user)
):
    if not payload.raw_text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    return parse_job_description(payload.raw_text)

@router.post("/generate-followup")
def ai_generate_followup(
    payload: FollowUpRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    app = db.query(JobApplication).filter(
        JobApplication.id == payload.application_id,
        JobApplication.user_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    draft = generate_followup_email(
        company_name=app.company_name,
        job_title=app.job_title,
        applied_date=str(app.applied_date),
        notes=app.notes or ""
    )
    return {"draft": draft}

@router.post("/match-resume")
async def match_resume_with_job(
    job_description: str = Form(...),
    resume_file: UploadFile = File(...),
    application_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    allowed_extensions = (".pdf", ".docx", ".txt")
    if not resume_file.filename.lower().endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="Invalid file format. Upload PDF, DOCX, or TXT.")

    content = await resume_file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        resume_text = extract_text_from_file(content, resume_file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    result = analyze_resume_match(resume_text=resume_text, job_description=job_description)

    if application_id:
        app_record = db.query(JobApplication).filter(
            JobApplication.id == application_id,
            JobApplication.user_id == current_user.id
        ).first()
        if app_record:
            app_record.match_score = result.get("match_score", 0)
            app_record.missing_skills = ", ".join(result.get("missing_skills", []))
            db.commit()

    return result