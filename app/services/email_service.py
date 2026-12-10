import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL")

def send_email_alert(subject: str, message_body: str, recipient: str = None) -> bool:
    target_email = recipient or NOTIFICATION_EMAIL
    if not (SMTP_SERVER and SENDER_EMAIL and SENDER_PASSWORD and target_email):
        print("\n--- [CONSOLE NOTIFICATION LOG] ---")
        print(f"To: {target_email or 'Default Admin'}")
        print(f"Subject: {subject}")
        print(f"Body:\n{message_body}")
        print("----------------------------------\n")
        return True

    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = target_email
        msg["Subject"] = subject
        msg.attach(MIMEText(message_body, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, target_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email alert: {e}")
        return False