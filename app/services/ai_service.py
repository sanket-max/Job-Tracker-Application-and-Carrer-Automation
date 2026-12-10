import os
import io
import json
import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

# Supported model
MODEL_CANDIDATES = [
    "gemini-3.8-flash"
]

def get_ai_client():
    if not API_KEY:
        return None
    return genai.Client(api_key=API_KEY)

def generate_with_fallback(prompt: str, response_mime_type: str = None, max_tokens: int = 500) -> str:
    """Sends prompt with 503/429 retry handling."""
    client = get_ai_client()
    if not client:
        raise ValueError("GEMINI_API_KEY is missing in your .env file.")

    config = types.GenerateContentConfig(
        max_output_tokens=max_tokens,
        temperature=0.2
    )
    if response_mime_type:
        config.response_mime_type = response_mime_type

    last_error = None
    for model_name in MODEL_CANDIDATES:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config
            )
            if response and response.text:
                return response.text
        except APIError as e:
            if e.code in (503, 429) or "UNAVAILABLE" in str(e):
                last_error = e
                time.sleep(1)
                continue
            raise e
        except Exception as e:
            last_error = e
            continue

    raise RuntimeError(f"Model request failed: {last_error}")

def parse_job_description(raw_text: str) -> dict:
    if not API_KEY:
        return {
            "company_name": "",
            "job_title": "",
            "salary_range": "",
            "notes": "GEMINI_API_KEY missing in .env."
        }

    prompt = f"""
    Extract job details and return ONLY a JSON object:
    {{
      "company_name": "string",
      "job_title": "string",
      "salary_range": "string",
      "notes": "concise 2-sentence summary of required skills"
    }}

    Text:
    \"\"\"{raw_text[:2000]}\"\"\"
    """

    try:
        raw_response = generate_with_fallback(prompt, response_mime_type="application/json", max_tokens=300)
        cleaned = raw_response.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except Exception as e:
        return {
            "company_name": "",
            "job_title": "",
            "salary_range": "",
            "notes": f"AI Parsing error: {str(e)}"
        }

def generate_followup_email(company_name: str, job_title: str, applied_date: str, notes: str) -> str:
    if not API_KEY:
        return "GEMINI_API_KEY is not configured in .env."

    prompt = f"""
    Write a short, polite follow-up email under 100 words.
    Company: {company_name}
    Role: {job_title}
    Applied Date: {applied_date}
    Context: {notes[:300] if notes else 'Online application'}

    Provide Subject and Body.
    """

    try:
        return generate_with_fallback(prompt, max_tokens=250).strip()
    except Exception as e:
        return f"Failed to generate draft: {str(e)}"

def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    filename = filename.lower()
    text = ""
    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    elif filename.endswith(".docx"):
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join([p.text for p in doc.paragraphs if p.text])
    elif filename.endswith(".txt"):
        text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Unsupported format. Use PDF, DOCX, or TXT.")
    return text.strip()

def analyze_resume_match(resume_text: str, job_description: str) -> dict:
    if not API_KEY:
        return {
            "match_score": 0,
            "summary": "GEMINI_API_KEY missing in .env.",
            "matching_skills": [],
            "missing_skills": [],
            "recommendations": []
        }

    prompt = f"""
    Score ATS match between resume and job description (0-100).
    Return ONLY JSON:
    {{
      "match_score": int,
      "summary": "max 25 words overview",
      "matching_skills": ["top 4 matched skills"],
      "missing_skills": ["top 4 missing skills"],
      "recommendations": ["top 2 resume improvements"]
    }}

    RESUME:
    {resume_text[:2500]}

    JOB:
    {job_description[:1500]}
    """

    try:
        raw_response = generate_with_fallback(prompt, response_mime_type="application/json", max_tokens=400)
        cleaned = raw_response.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except Exception as e:
        return {
            "match_score": 0,
            "summary": f"Evaluation error: {str(e)}",
            "matching_skills": [],
            "missing_skills": [],
            "recommendations": []
        }