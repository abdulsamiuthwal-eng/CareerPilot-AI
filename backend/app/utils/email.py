"""
Email service for sending transactional emails.
Supports SMTP with HTML templates.
"""

from typing import Optional, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.EMAIL_FROM

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
    ) -> bool:
        if not self.smtp_host or not self.smtp_user:
            return self._log_email(to_email, subject)

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = to_email

        if text_content:
            msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def _log_email(self, to_email: str, subject: str):
        print(f"[EMAIL] To: {to_email}, Subject: {subject}")
        return True

    async def send_verification_email(self, email: str, token: str):
        verify_url = f"{settings.APP_URL or 'http://localhost:5173'}/auth/verify-email?token={token}"
        html = f"""
        <div style="max-width:600px;margin:0 auto;padding:40px 20px;font-family:Inter,sans-serif;">
            <div style="text-align:center;margin-bottom:32px;">
                <div style="width:48px;height:48px;background:linear-gradient(135deg,#4F8EF7,#7AADFF);border-radius:12px;display:inline-flex;align-items:center;justify-content:center;margin-bottom:16px;">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4c0 2-4 6-4 6s-4-4-4-6a4 4 0 0 1 4-4z"/><path d="M8 14h8"/><path d="M8 18h8"/><path d="M12 22v-6"/><path d="M2 22h20"/></svg>
                </div>
                <h1 style="font-size:24px;color:#1C1C1C;margin:0;">Verify your email</h1>
            </div>
            <p style="color:#5F6368;font-size:16px;line-height:1.6;margin-bottom:24px;">Click the button below to verify your email address and activate your CareerPilot AI account.</p>
            <div style="text-align:center;margin-bottom:32px;">
                <a href="{verify_url}" style="display:inline-block;padding:12px 32px;background:#4F8EF7;color:white;text-decoration:none;border-radius:10px;font-size:16px;font-weight:600;">Verify Email</a>
            </div>
            <p style="color:#9CA0A4;font-size:14px;">This link expires in 24 hours. If you didn't create an account, ignore this email.</p>
        </div>
        """
        await self.send_email(email, "Verify your CareerPilot AI account", html)

    async def send_password_reset_email(self, email: str, token: str):
        reset_url = f"{settings.APP_URL or 'http://localhost:5173'}/auth/reset-password?token={token}"
        html = f"""
        <div style="max-width:600px;margin:0 auto;padding:40px 20px;font-family:Inter,sans-serif;">
            <div style="text-align:center;margin-bottom:32px;">
                <h1 style="font-size:24px;color:#1C1C1C;margin:0;">Reset your password</h1>
            </div>
            <p style="color:#5F6368;font-size:16px;line-height:1.6;margin-bottom:24px;">Click the button below to reset your password. This link expires in 1 hour.</p>
            <div style="text-align:center;margin-bottom:32px;">
                <a href="{reset_url}" style="display:inline-block;padding:12px 32px;background:#4F8EF7;color:white;text-decoration:none;border-radius:10px;font-size:16px;font-weight:600;">Reset Password</a>
            </div>
            <p style="color:#9CA0A4;font-size:14px;">If you didn't request a password reset, ignore this email.</p>
        </div>
        """
        await self.send_email(email, "Reset your CareerPilot AI password", html)


email_service = EmailService()
