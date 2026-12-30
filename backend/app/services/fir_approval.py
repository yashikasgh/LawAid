from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import hashlib
import secrets
import smtplib

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.fir_approval_otp import FIRApprovalOTP


OTP_TTL_MINUTES = 10
MAX_OTP_ATTEMPTS = 5


def issue_approval_otp(db: Session, officer_id: int, approval_id: str) -> str:
    code = f"{secrets.randbelow(1_000_000):06d}"
    db.query(FIRApprovalOTP).filter(
        FIRApprovalOTP.officer_id == officer_id,
        FIRApprovalOTP.approval_id == approval_id,
    ).delete(synchronize_session=False)
    db.add(FIRApprovalOTP(
        officer_id=officer_id,
        approval_id=approval_id,
        code_hash=hashlib.sha256(code.encode("utf-8")).hexdigest(),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=OTP_TTL_MINUTES),
        attempts=0,
        consumed=0,
    ))
    db.commit()
    return code


def revoke_approval_otp(db: Session, officer_id: int, approval_id: str) -> None:
    db.query(FIRApprovalOTP).filter(
        FIRApprovalOTP.officer_id == officer_id,
        FIRApprovalOTP.approval_id == approval_id,
    ).delete(synchronize_session=False)
    db.commit()


def deliver_approval_otp(recipient: str, code: str) -> None:
    if not settings.SMTP_HOST or not settings.SMTP_FROM_EMAIL:
        raise RuntimeError("SMTP approval-code delivery is not configured.")
    message = EmailMessage()
    message["Subject"] = "LawAid FIR approval code"
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient
    message.set_content(f"Your LawAid FIR approval code is {code}. It expires in {OTP_TTL_MINUTES} minutes.")
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as client:
        if settings.SMTP_USE_TLS:
            client.starttls()
        if settings.SMTP_USERNAME:
            client.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD or "")
        client.send_message(message)


def verify_approval_otp(db: Session, officer_id: int, approval_id: str, code: str) -> bool:
    pending = db.query(FIRApprovalOTP).filter(
        FIRApprovalOTP.officer_id == officer_id,
        FIRApprovalOTP.approval_id == approval_id,
        FIRApprovalOTP.consumed == 0,
    ).with_for_update().first()
    if not pending:
        return False
    expires_at = pending.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        db.delete(pending)
        db.commit()
        return False

    pending.attempts += 1
    supplied_hash = hashlib.sha256((code or "").encode("utf-8")).hexdigest()
    valid = secrets.compare_digest(pending.code_hash, supplied_hash)
    if valid or pending.attempts >= MAX_OTP_ATTEMPTS:
        db.delete(pending)
    db.commit()
    return valid
