import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import datetime, time, timedelta, timezone
from sqlalchemy import select
from app.config import settings
from app.database import SessionLocal
from app.models import User, Service, Slot
from app.security import hash_password

def seed():
    if not settings.admin_password:
        raise RuntimeError("ADMIN_PASSWORD must be configured before seeding")
    db = SessionLocal()
    try:
        email = settings.admin_email.strip().lower()
        admin = db.scalar(select(User).where(User.email == email))
        if admin is None:
            admin = User(email=email, full_name="SlotWise Administrator", password_hash=hash_password(settings.admin_password), role="admin")
            db.add(admin)
        else:
            admin.role = "admin"
            admin.password_hash = hash_password(settings.admin_password)
        services = list(db.scalars(select(Service).order_by(Service.id)))
        if not services:
            services = [Service(name="General Consultation", description="A focused consultation.", duration_minutes=30), Service(name="Dental Cleaning", description="Routine dental cleaning.", duration_minutes=45), Service(name="Wellness Check", description="Preventive wellness screening.", duration_minutes=60)]
            db.add_all(services); db.flush()
        now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        for service in services:
            for day in range(1, 8):
                start = datetime.combine((now + timedelta(days=day)).date(), time(9, 0), tzinfo=timezone.utc)
                for index in range(4):
                    starts_at = start + timedelta(minutes=index * 60)
                    exists = db.scalar(select(Slot.id).where(Slot.service_id == service.id, Slot.starts_at == starts_at))
                    if not exists:
                        db.add(Slot(service_id=service.id, starts_at=starts_at, ends_at=starts_at + timedelta(minutes=service.duration_minutes)))
        db.commit()
    except Exception:
        db.rollback(); raise
    finally:
        db.close()

if __name__ == "__main__": seed()
