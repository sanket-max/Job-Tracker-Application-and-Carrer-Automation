from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import engine, Base
import app.models.user
import app.models.application
from app.routes.applications import router as application_router
from app.routes.auth import router as auth_router
from app.routes.ai import router as ai_router
from app.services.scheduler import start_scheduler, stop_scheduler

Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()

app = FastAPI(
    title="Job Application Tracker API",
    description="Multi-user Job Tracker with AI integration and live visual reports.",
    version="3.0.0",
    lifespan=lifespan
)

templates = Jinja2Templates(directory="app/templates")

app.include_router(auth_router)
app.include_router(application_router)
app.include_router(ai_router)

@app.get("/", response_class=HTMLResponse)
def serve_dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={}
    )