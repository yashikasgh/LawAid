"""Persist short-lived FIR approval OTP state."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a91e0a2c74d1"
down_revision: Union[str, Sequence[str], None] = "f3b7c8d9e0f1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "fir_approval_otps",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("officer_id", sa.Integer(), nullable=False),
        sa.Column("approval_id", sa.String(), nullable=False),
        sa.Column("code_hash", sa.String(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("consumed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.UniqueConstraint("officer_id", "approval_id", name="uq_fir_approval_otp_session"),
    )
    op.create_index("ix_fir_approval_otps_officer_id", "fir_approval_otps", ["officer_id"])


def downgrade() -> None:
    op.drop_index("ix_fir_approval_otps_officer_id", table_name="fir_approval_otps")
    op.drop_table("fir_approval_otps")
