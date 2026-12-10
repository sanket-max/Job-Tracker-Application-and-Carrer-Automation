import csv
import io
import base64
from io import BytesIO
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage

from app.database import get_db
from app.models.application import JobApplication
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationUpdate, ApplicationResponse, PDFExportRequest
from app.auth import get_current_user

router = APIRouter(prefix="/applications", tags=["Job Applications"])

def build_filtered_query(db: Session, user_id: int, status_filter: Optional[str] = None, search: Optional[str] = None):
    query = db.query(JobApplication).filter(JobApplication.user_id == user_id)
    if status_filter:
        query = query.filter(JobApplication.status.ilike(status_filter))
    if search:
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                JobApplication.company_name.ilike(search_pattern),
                JobApplication.job_title.ilike(search_pattern)
            )
        )
    return query

@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    app_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_application = JobApplication(**app_data.model_dump(), user_id=current_user.id)
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    return db_application

@router.get("/", response_model=List[ApplicationResponse])
def get_all_applications(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = build_filtered_query(db, current_user.id, status_filter, search)
    return query.order_by(JobApplication.applied_date.desc()).all()

@router.get("/analytics")
def get_application_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total = db.query(JobApplication).filter(JobApplication.user_id == current_user.id).count()

    status_counts_raw = db.query(
        JobApplication.status,
        func.count(JobApplication.id)
    ).filter(JobApplication.user_id == current_user.id).group_by(JobApplication.status).all()

    status_distribution = {"Applied": 0, "Interviewing": 0, "Offered": 0, "Rejected": 0}
    for label, count in status_counts_raw:
        status_distribution[label] = count

    timeline_raw = db.query(
        JobApplication.applied_date,
        func.count(JobApplication.id)
    ).filter(JobApplication.user_id == current_user.id).group_by(
        JobApplication.applied_date
    ).order_by(JobApplication.applied_date.asc()).all()

    offers = status_distribution.get("Offered", 0)
    interviewing = status_distribution.get("Interviewing", 0)
    interview_rate = round((interviewing + offers) / total * 100, 1) if total > 0 else 0
    offer_rate = round(offers / total * 100, 1) if total > 0 else 0

    return {
        "total": total,
        "interview_rate": interview_rate,
        "offer_rate": offer_rate,
        "status_distribution": status_distribution,
        "timeline": {
            "labels": [str(x[0]) for x in timeline_raw],
            "data": [x[1] for x in timeline_raw]
        }
    }

@router.get("/export/csv")
def export_applications_csv(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = build_filtered_query(db, current_user.id, status_filter, search)
    applications = query.order_by(JobApplication.applied_date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Company", "Title", "Status", "Match Score", "Applied", "Follow-up", "Notes"])

    for app in applications:
        writer.writerow([
            app.id, app.company_name, app.job_title, app.status,
            f"{app.match_score}%" if app.match_score else "",
            app.applied_date, app.follow_up_date or "", app.notes or ""
        ])

    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=job_applications.csv"}
    )

@router.post("/export/pdf")
def export_applications_pdf(
    chart_payload: PDFExportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    applications = db.query(JobApplication).filter(
        JobApplication.user_id == current_user.id
    ).order_by(JobApplication.applied_date.desc()).all()

    total_apps = len(applications)
    status_counts = {"Applied": 0, "Interviewing": 0, "Offered": 0, "Rejected": 0}
    for app in applications:
        status_counts[app.status] = status_counts.get(app.status, 0) + 1

    offers = status_counts.get("Offered", 0)
    interviewing = status_counts.get("Interviewing", 0)
    interview_rate = round((interviewing + offers) / total_apps * 100, 1) if total_apps > 0 else 0
    offer_rate = round(offers / total_apps * 100, 1) if total_apps > 0 else 0

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontSize=18, leading=22, textColor=colors.HexColor('#0f172a'))
    subtitle_style = ParagraphStyle('DocSub', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#64748b'), spaceAfter=12)
    heading_style = ParagraphStyle('SectionHeading', parent=styles['Heading2'], fontSize=11, leading=14, textColor=colors.HexColor('#1e293b'), spaceBefore=8, spaceAfter=4)
    cell_style = ParagraphStyle('TableCell', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.HexColor('#334155'))

    story.append(Paragraph("Job Application Analytics Report", title_style))
    generated_on = datetime.utcnow().strftime("%B %d, %Y at %H:%M UTC")
    story.append(Paragraph(f"Candidate: <b>{current_user.full_name}</b> ({current_user.email}) &nbsp;|&nbsp; Generated: {generated_on}", subtitle_style))

    # Metrics Summary
    story.append(Paragraph("Executive Summary", heading_style))
    kpi_data = [
        ["Total Applications", "Interviewing / Rate", "Offers / Rate"],
        [str(total_apps), f"{interviewing} ({interview_rate}%)", f"{offers} ({offer_rate}%)"]
    ]
    kpi_table = Table(kpi_data, colWidths=[180, 180, 180])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_table)

    # Decode and append embedded charts
    def decode_chart(base64_str: Optional[str]):
        if not base64_str:
            return None
        try:
            if "," in base64_str:
                base64_str = base64_str.split(",")[1]
            return BytesIO(base64.b64decode(base64_str))
        except Exception:
            return None

    doughnut_stream = decode_chart(chart_payload.doughnut_chart_base64)
    velocity_stream = decode_chart(chart_payload.velocity_chart_base64)

    chart_cells = []
    if doughnut_stream:
        chart_cells.append(RLImage(doughnut_stream, width=220, height=130))
    else:
        chart_cells.append(Paragraph("Doughnut chart unavailable", cell_style))

    if velocity_stream:
        chart_cells.append(RLImage(velocity_stream, width=310, height=130))
    else:
        chart_cells.append(Paragraph("Velocity chart unavailable", cell_style))

    story.append(Spacer(1, 6))
    story.append(Paragraph("Visual Analytics", heading_style))
    charts_table = Table([chart_cells], colWidths=[225, 315])
    charts_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(charts_table)
    story.append(Spacer(1, 8))

    # Activity Table
    story.append(Paragraph("Application Activity Log", heading_style))
    table_rows = [["Company", "Role", "Status", "Match", "Applied"]]
    for app in applications[:18]:
        table_rows.append([
            Paragraph(app.company_name, cell_style),
            Paragraph(app.job_title, cell_style),
            Paragraph(app.status, cell_style),
            Paragraph(f"{app.match_score}%" if app.match_score else "—", cell_style),
            Paragraph(str(app.applied_date), cell_style)
        ])
    if len(table_rows) == 1:
        table_rows.append([Paragraph("No applications logged.", cell_style), "", "", "", ""])

    apps_table = Table(table_rows, colWidths=[140, 160, 90, 60, 90])
    apps_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(apps_table)

    doc.build(story)
    buffer.seek(0)
    filename = f"report_{current_user.full_name.replace(' ', '_').lower()}.pdf"

    return Response(
        content=buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.patch("/{app_id}", response_model=ApplicationResponse)
def update_application(
    app_id: int,
    app_update: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    application = db.query(JobApplication).filter(
        JobApplication.id == app_id,
        JobApplication.user_id == current_user.id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    for key, value in app_update.model_dump(exclude_unset=True).items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)
    return application

@router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    application = db.query(JobApplication).filter(
        JobApplication.id == app_id,
        JobApplication.user_id == current_user.id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(application)
    db.commit()
    return None