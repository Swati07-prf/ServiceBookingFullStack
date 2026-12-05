"""Insert demo services."""
from alembic import op
import sqlalchemy as sa
revision = "0002_seed_services"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.bulk_insert(sa.table("services", sa.column("name", sa.String), sa.column("description", sa.Text), sa.column("duration_minutes", sa.Integer), sa.column("is_active", sa.Boolean)), [{"name": "General Consultation", "description": "A focused 30-minute consultation.", "duration_minutes": 30, "is_active": True}, {"name": "Dental Cleaning", "description": "Routine dental cleaning appointment.", "duration_minutes": 45, "is_active": True}, {"name": "Wellness Check", "description": "Preventive wellness screening.", "duration_minutes": 60, "is_active": True}])

def downgrade():
    op.execute("DELETE FROM services WHERE name IN ('General Consultation', 'Dental Cleaning', 'Wellness Check')")
