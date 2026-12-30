from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.fir_approval_otp import FIRApprovalOTP
from app.services.fir_approval import issue_approval_otp, verify_approval_otp
from app.services import fir_approval
from app.routers.police import ApprovalOTPRequest, request_fir_approval_otp
from fastapi import HTTPException
from types import SimpleNamespace


def make_session():
    engine = create_engine("sqlite://")
    FIRApprovalOTP.__table__.create(engine)
    return sessionmaker(bind=engine)()


def test_approval_otp_is_persisted_and_one_time():
    db = make_session()
    try:
        code = issue_approval_otp(db, officer_id=7, approval_id="approval-1")
        record = db.query(FIRApprovalOTP).one()
        assert record.code_hash != code
        expiry = record.expires_at
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        assert expiry > datetime.now(timezone.utc)
        assert verify_approval_otp(db, 7, "approval-1", code) is True
        assert verify_approval_otp(db, 7, "approval-1", code) is False
    finally:
        db.close()


def test_expired_approval_otp_is_rejected_and_removed():
    db = make_session()
    try:
        code = issue_approval_otp(db, officer_id=7, approval_id="approval-2")
        record = db.query(FIRApprovalOTP).one()
        record.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()
        assert verify_approval_otp(db, 7, "approval-2", code) is False
        assert db.query(FIRApprovalOTP).count() == 0
    finally:
        db.close()


def test_smtp_delivery_fails_closed_when_unconfigured(monkeypatch):
    monkeypatch.setattr(fir_approval.settings, "SMTP_HOST", None)
    monkeypatch.setattr(fir_approval.settings, "SMTP_FROM_EMAIL", None)
    try:
        fir_approval.deliver_approval_otp("officer@example.test", "123456")
        assert False, "delivery should fail without SMTP configuration"
    except RuntimeError as exc:
        assert "not configured" in str(exc)


def test_smtp_delivery_uses_configured_transport(monkeypatch):
    calls = {}

    class SMTPStub:
        def __init__(self, host, port, timeout):
            calls.update(host=host, port=port, timeout=timeout)
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def starttls(self):
            calls["tls"] = True
        def login(self, username, password):
            calls["login"] = (username, password)
        def send_message(self, message):
            calls["recipient"] = message["To"]
            calls["body"] = message.get_content()

    monkeypatch.setattr(fir_approval.settings, "SMTP_HOST", "smtp.example.test")
    monkeypatch.setattr(fir_approval.settings, "SMTP_PORT", 2525)
    monkeypatch.setattr(fir_approval.settings, "SMTP_FROM_EMAIL", "noreply@example.test")
    monkeypatch.setattr(fir_approval.settings, "SMTP_USERNAME", "mailer")
    monkeypatch.setattr(fir_approval.settings, "SMTP_PASSWORD", "test-password")
    monkeypatch.setattr(fir_approval.settings, "SMTP_USE_TLS", True)
    monkeypatch.setattr(fir_approval.smtplib, "SMTP", SMTPStub)
    fir_approval.deliver_approval_otp("officer@example.test", "654321")
    assert calls["host"] == "smtp.example.test"
    assert calls["port"] == 2525
    assert calls["recipient"] == "officer@example.test"
    assert calls["tls"] is True
    assert calls["login"] == ("mailer", "test-password")
    assert "654321" in calls["body"]


def test_otp_route_revokes_persisted_code_when_delivery_fails(monkeypatch):
    db = make_session()
    monkeypatch.setattr(fir_approval, "deliver_approval_otp", lambda recipient, code: (_ for _ in ()).throw(RuntimeError("SMTP unavailable")))
    try:
        try:
            request_fir_approval_otp(
                ApprovalOTPRequest(approval_id="approval-fail"),
                current_user=SimpleNamespace(id=9, email="officer@example.test"),
                db=db,
            )
            assert False, "route should fail closed"
        except HTTPException as exc:
            assert exc.status_code == 503
        assert db.query(FIRApprovalOTP).count() == 0
    finally:
        db.close()
