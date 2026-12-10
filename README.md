🚀 Job Application Tracker & Career Automation System

A full-stack web application designed to streamline the modern job search. Instead of juggling scattered spreadsheets and manually screening job descriptions, this system centralizes application tracking, automates follow-up reminders, and uses AI to match resumes against job descriptions in real time.

✨ Key Features

📊 Centralized Pipeline & Analytics: Track applications across stages (Applied, Interviewing, Offer, Rejected) with interactive Chart.js visualizations showing pipeline distribution and response rates.

🤖 AI Resume & Job Description Matcher: Powered by the Google Gemini API, the system parses raw job descriptions, compares them against your resume, generates an ATS Match Score, and highlights missing keywords/skills.

⏰ Automated Follow-Up Reminders: Integrated background jobs via APScheduler monitor application timelines and generate tailored follow-up email drafts when a role goes quiet.

📄 One-Click Report Exports: Generate and download clean summaries of your job search history in CSV, Excel, and PDF formats (powered by ReportLab).

🔐 Secure User Authentication: Protects user data and resumes with JWT (JSON Web Tokens) and bcrypt password hashing.

🛠️ Tech Stack

Layer

Technologies

Backend

Python 3.10+, FastAPI, Pydantic, Uvicorn

Database & ORM

SQLAlchemy, SQLite (Local) / PostgreSQL (Production)

AI & Background Jobs

Google Gemini API (google-genai), APScheduler

Frontend

HTML5, CSS3, Bootstrap 5, Jinja2 Templates, Vanilla JS, Chart.js

Reporting & Exports

ReportLab (PDF), Pandas / CSV

Security & DevOps

JWT, Passlib (bcrypt), Docker

📂 Project Structure

job-tracker-automation/
├── app/
│   ├── api/                 # FastAPI route handlers (auth, jobs, ai, exports)
│   ├── core/                # Config, security (JWT/bcrypt), and scheduler setup
│   ├── models/              # SQLAlchemy database models
│   ├── schemas/             # Pydantic request/response validation schemas
│   ├── services/            # Gemini AI integration & PDF/CSV export logic
│   ├── static/              # CSS, JS, and Chart.js scripts
│   ├── templates/           # Jinja2 HTML views
│   └── main.py              # FastAPI application entry point
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables
└── README.md                # Project documentation


🚀 Getting Started

Prerequisites

Python 3.10 or higher

A Google Gemini API Key

Docker (optional, for containerized setup)

1. Clone the Repository

git clone https://github.com/yourusername/job-application-tracker.git
cd job-application-tracker


2. Set Up a Virtual Environment & Install Dependencies

python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt


3. Configure Environment Variables

Create a .env file in the root directory based on .env.example:

DATABASE_URL=sqlite:///./job_tracker.db
SECRET_KEY=your_super_secret_jwt_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GEMINI_API_KEY=your_google_gemini_api_key


4. Run the Application

uvicorn app.main:app --reload


Open your browser and navigate to http://127.0.0.1:8000 (or http://127.0.0.1:8000/docs to explore the interactive Swagger API documentation).

🔮 Future Enhancements

[ ] Browser extension to one-click save job postings directly from LinkedIn and Indeed.

[ ] Direct Gmail/Outlook API integration to automatically update application status upon receiving interview invites or rejection emails.

[ ] AI-assisted cover letter generator tailored to specific company profiles.

📄 License

This project is licensed under the MIT License — feel free to use, modify, and build upon it.
