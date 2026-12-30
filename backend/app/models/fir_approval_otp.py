from sqlalchemy import Column, DateTime, Integer, String, UniqueConstraint
from sqlalchemy.sql import func

from app.core.database import Base


class FIRApprovalOTP(Base):
    __tablename__ = "fir_approval_otps"
    __table_args__ = (UniqueConstraint("officer_id", "approval_id", name="uq_fir_approval_otp_session"),)

    id = Column(Integer, primary_key=True, index=True)
    officer_id = Column(Integer, nullable=False, index=True)
    approval_id = Column(String, nullable=False)
    code_hash = Column(String, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    attempts = Column(Integer, nullable=False, default=0)
    consumed = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
