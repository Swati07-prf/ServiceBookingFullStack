"""Create SlotWise core tables."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("email", sa.String(254), nullable=False), sa.Column("full_name", sa.String(100), nullable=False), sa.Column("phone", sa.String(20)), sa.Column("password_hash", sa.String(256), nullable=False), sa.Column("role", sa.String(16), server_default="user", nullable=False), sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.CheckConstraint("role IN ('user', 'admin')", name="ck_users_role"), sa.CheckConstraint("email = lower(email)", name="ck_users_email_lower"), sa.UniqueConstraint("email", name="uq_users_email"))
    op.create_index("ix_users_email", "users", ["email"], unique=False)
    op.create_table("services", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("name", sa.String(100), nullable=False), sa.Column("description", sa.Text(), server_default="", nullable=False), sa.Column("duration_minutes", sa.Integer(), nullable=False), sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False), sa.CheckConstraint("duration_minutes BETWEEN 5 AND 240", name="ck_services_duration"), sa.UniqueConstraint("name", name="uq_services_name"))
    op.create_table("slots", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("service_id", sa.Integer(), sa.ForeignKey("services.id", ondelete="RESTRICT"), nullable=False), sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False), sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False), sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.CheckConstraint("ends_at > starts_at", name="ck_slots_valid_range"))
    op.create_index("ix_slots_starts_at", "slots", ["starts_at"])
    op.create_index("ix_slots_service_starts", "slots", ["service_id", "starts_at"], unique=True)
    op.create_table("bookings", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False), sa.Column("slot_id", sa.Integer(), sa.ForeignKey("slots.id", ondelete="RESTRICT"), nullable=False), sa.Column("status", sa.String(16), server_default="confirmed", nullable=False), sa.Column("notes", sa.String(500)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("cancelled_at", sa.DateTime(timezone=True)), sa.CheckConstraint("status IN ('confirmed', 'cancelled', 'completed')", name="ck_bookings_status"))
    op.create_index("uq_bookings_confirmed_slot", "bookings", ["slot_id"], unique=True, postgresql_where=sa.text("status = 'confirmed'"))
    op.create_index("ix_bookings_user_created", "bookings", ["user_id", "created_at"])

def downgrade():
    op.drop_index("ix_bookings_user_created", table_name="bookings")
    op.drop_index("uq_bookings_confirmed_slot", table_name="bookings")
    op.drop_table("bookings")
    op.drop_index("ix_slots_service_starts", table_name="slots")
    op.drop_index("ix_slots_starts_at", table_name="slots")
    op.drop_table("slots")
    op.drop_table("services")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
