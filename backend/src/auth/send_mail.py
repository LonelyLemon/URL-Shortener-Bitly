import smtplib
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
# from fastapi import BackgroundTasks
from pydantic_settings import BaseSettings
import asyncio

BASE_DIR = Path(__file__).resolve().parent.parent.parent 
ROOT_DIR = BASE_DIR.parent   


class MailConfig(BaseSettings):
    MAIL_SERVER: str = "smtp.sendgrid.net"
    MAIL_PORT: int = 2525
    MAIL_USERNAME: str 
    MAIL_PASSWORD: str 
    MAIL_FROM: str 
    MAIL_TLS: bool = True
    FRONTEND_URL: str 


    class Config:
        env_file = str(ROOT_DIR / ".env")
        env_file_encoding = "utf-8"
        extra = "ignore"


mail_settings = MailConfig()


def _send_email(to_email: str, subject: str, body: str):
    msg = MIMEMultipart()
    msg["From"] = f"ChatBotAI Support <{mail_settings.MAIL_FROM}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(mail_settings.MAIL_SERVER, mail_settings.MAIL_PORT) as server:
            if mail_settings.MAIL_TLS:
                server.starttls()
            server.login(mail_settings.MAIL_USERNAME, mail_settings.MAIL_PASSWORD)
            server.sendmail(mail_settings.MAIL_FROM, to_email, msg.as_string())
    except Exception as e:
        raise RuntimeError(f"Failed to send email: {str(e)}")


async def send_reset_email(ctx, to_email: str, reset_token: str):
    subject = "Password Reset Request"
    reset_link = f"{mail_settings.FRONTEND_URL}/reset-password?token={reset_token}"

    body = f"""
    <h2>Reset Your Password</h2>
    <p>We received a request to reset your password.</p>
    <p>Click the link below to reset it:</p>
    <a href="{reset_link}">{reset_link}</a>
    <br>
    <p>If you did not request this, please ignore.</p>
    """
    return _send_email(to_email, subject, body)
    # # chạy background task
    # background_tasks.add_task(_send_email, to_email, subject, body)
    # loop = asyncio.get_event_loop()
    # await loop.run_in_executor(None, _send_email, to_email, subject, body)

async def send_verification_email(ctx, to_email: str, verification_link: str):
    subject = "Verify your email"
    body = f"""
    <h2>Verify your email</h2>
    <p>Click the link below to verify your email address:</p>
    <a href="{verification_link}">{verification_link}</a>
    <p>This link expires in 24 hours.</p>
    """
    return _send_email(to_email, subject, body)

async def send_login_otp_email(ctx, to_email: str, code: str):
    subject = "Your login verification code"
    body = f"""
    <h2>Login verification</h2>
    <p>Use this 6-digit code to continue logging in:</p>
    <h3 style="letter-spacing:3px">{code}</h3>
    <p>This code expires in 5 minutes.</p>
    """
    return _send_email(to_email, subject, body)
