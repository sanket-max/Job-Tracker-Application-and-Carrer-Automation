# 🚀 Job Application Tracker & Career Automation System

A full-stack web application designed to replace manual spreadsheets during a job search. It combines centralized application tracking and pipeline analytics with AI-powered resume screening, missing skill detection, and automated follow-up reminders.

---

## ✨ Key Features

* **Centralized Application Dashboard:** Track company names, job roles, application statuses (*Applied, Interviewing, Offer, Rejected*), and key deadlines in one place.
* **Visual Pipeline Analytics:** Interactive **Chart.js** charts display application stage breakdowns and response rates at a glance.
* **AI Job Description & Resume Matching:** Powered by the **Google Gemini API**, the app parses raw job descriptions, compares them against your resume, calculates an **ATS match score**, and highlights missing technical skills.
* **Automated Follow-Up Reminders:** Background jobs powered by **APScheduler** monitor upcoming follow-up dates and generate tailored follow-up email drafts for specific roles.
* **Multi-Format Report Exports:** Export clean, formatted job search summaries in **CSV**, **Excel**, and **PDF** (built with **ReportLab**) for offline tracking or sharing.
* **Secure Authentication:** User registration and login protected by **JWT (JSON Web Tokens)** and **bcrypt** password hashing.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & API** | Python, FastAPI, Pydantic |
| **Database & ORM** | SQLAlchemy, SQLite / PostgreSQL |
| **AI & Background Tasks** | Google Gemini API, APScheduler |
| **Frontend UI** | HTML5, CSS3, Bootstrap 5, Jinja2, Vanilla JavaScript, Chart.js |
| **Reporting & Exports** | ReportLab (PDF), CSV / Excel |
| **Security & Deployment** | JWT, bcrypt, Docker |

---

## 📂 Project Structure

```text
Job-Tracker-Application-and-Carrer-Automation/
├── app/
│   ├── main.py              # FastAPI entry point and route registration
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic validation schemas
│   ├── database.py          # Database engine and session setup
│   ├── auth.py              # JWT authentication and bcrypt password hashing
│   ├── ai_service.py        # Google Gemini API integration for JD parsing & ATS scoring
│   ├── scheduler.py         # APScheduler background jobs for follow-up reminders
│   └── export_service.py    # ReportLab PDF, CSV, and Excel report generation
├── templates/               # Jinja2 HTML templates
├── static/                  # CSS, JavaScript, and Chart.js assets
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables
└── README.md                # Project documentation
```

---

## ⚙️ Local Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/sanket-max/Job-Tracker-Application-and-Carrer-Automation.git](https://github.com/sanket-max/Job-Tracker-Application-and-Carrer-Automation.git)
cd Job-Tracker-Application-and-Carrer-Automation
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your keys:
```env
DATABASE_URL=sqlite:///./job_tracker.db
SECRET_KEY=your_jwt_secret_key
GEMINI_API_KEY=your_google_gemini_api_key
```

### 5. Run the Application
```bash
uvicorn app.main:app --reload
```
Open your browser and visit `http://127.0.0.1:8000`.

---

## 🗺️ Future Roadmap

* Direct email sending integration via SMTP / Gmail API for one-click follow-ups.
* Browser extension to save job listings directly from LinkedIn and Naukri.
* Multi-resume version management for targeting different tech stacks.

---

## 👤 Author

**Sanket Malvi**  
* GitHub: [@sanket-max](https://github.com/sanket-max)
