import smtplib
from email.mime.text import MIMEText
from config import SMTP_SERVER, SMTP_PORT, EMAIL, PASSWORD, TO_EMAIL

def send_email(TO_EMAIL, otp):
    msg = MIMEText(f"Your OTP is {otp}")
    msg['Subject'] = "Your OTP"
    msg['From'] = EMAIL
    msg['To'] = TO_EMAIL

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(EMAIL, PASSWORD)
    server.sendmail(EMAIL, TO_EMAIL, msg.as_string())
    server.quit()