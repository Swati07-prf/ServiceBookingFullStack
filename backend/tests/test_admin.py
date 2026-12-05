from datetime import datetime,timedelta,timezone
from app.models import Service,Slot,Booking
from app.security import create_access_token,hash_password
def headers(u):return {"Authorization":f"Bearer {create_access_token(u.id)}"}
def setup(db):
 s=Service(name="Dental",description="",duration_minutes=30);db.add(s);db.flush();start=(datetime.now(timezone.utc)+timedelta(days=2)).replace(second=0,microsecond=0);slot=Slot(service_id=s.id,starts_at=start,ends_at=start+timedelta(minutes=30));db.add(slot);u=__import__('app.models',fromlist=['User']).User(email="member@example.com",full_name="Member One",password_hash=hash_password("Member123"));a=__import__('app.models',fromlist=['User']).User(email="admin@example.com",full_name="Admin One",password_hash=hash_password("Admin123"),role="admin");db.add_all([u,a]);db.commit();db.refresh(slot);b=Booking(user_id=u.id,slot_id=slot.id);db.add(b);db.commit();db.refresh(b);return u,a,b
def test_admin_booking_filters_complete_and_stats(client,db):
 user,admin,b=setup(db);h=headers(admin);r=client.get("/api/admin/bookings",headers=h,params={"user_email":"member@","status":"confirmed","page":1,"page_size":5});assert r.status_code==200 and r.json()["total"]==1 and r.json()["items"][0]["user"]["email"]=="member@example.com"
 stats=client.get("/api/admin/stats",headers=h).json();assert stats["counts"]["confirmed"]==1 and stats["slots_today"]==0
 assert client.post(f"/api/admin/bookings/{b.id}/complete",headers=h).json()["status"]=="completed"
 assert client.get("/api/admin/bookings",headers=h,params={"status":"confirmed"}).json()["total"]==0
def test_admin_cancel_override_and_non_admin_forbidden(client,db):
 user,admin,b=setup(db);assert client.post(f"/api/admin/bookings/{b.id}/cancel",headers=headers(user)).status_code==403;assert client.post(f"/api/admin/bookings/{b.id}/cancel",headers=headers(admin)).json()["status"]=="cancelled"
