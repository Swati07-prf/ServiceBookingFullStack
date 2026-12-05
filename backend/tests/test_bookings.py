from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from threading import Barrier
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.database import get_db
from app.models import Service,Slot,Booking,User
from app.security import hash_password,create_access_token
from app.services.booking_service import create_booking
from app.services.errors import DomainError
from sqlalchemy import create_engine
def setup_data(db,start_delta=timedelta(days=3)):
 service=Service(name="Consult",description="",duration_minutes=30);db.add(service);db.flush();start=(datetime.now(timezone.utc)+start_delta).replace(second=0,microsecond=0);slots=[Slot(service_id=service.id,starts_at=start+timedelta(hours=i),ends_at=start+timedelta(hours=i,minutes=30)) for i in range(4)];db.add_all(slots);user=User(email="one@example.com",full_name="User One",password_hash=hash_password("ValidPass123"));other=User(email="two@example.com",full_name="User Two",password_hash=hash_password("ValidPass123"));admin=User(email="admin@example.com",full_name="Admin User",password_hash=hash_password("ValidPass123"),role="admin");db.add_all([user,other,admin]);db.commit();[db.refresh(x) for x in slots];return service,slots,user,other,admin
def auth(user):return {"Authorization":f"Bearer {create_access_token(user.id)}"}
def test_create_conflict_overlap_and_history_owner(client,db):
 _,slots,user,other,_=setup_data(db);overlap=Slot(service_id=slots[0].service_id,starts_at=slots[0].starts_at+timedelta(minutes=15),ends_at=slots[0].ends_at+timedelta(minutes=15));db.add(overlap);db.commit();db.refresh(overlap)
 created=client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(user))
 assert created.status_code==201 and "password_hash" not in created.text
 assert client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(other)).status_code==409
 assert client.post("/api/bookings",json={"slot_id":overlap.id},headers=auth(user)).status_code==409
 assert client.get("/api/bookings/mine",headers=auth(other)).json()["total"]==0
 assert client.get("/api/bookings/mine",headers=auth(user)).json()["total"]==1
def test_concurrent_bookings_exactly_one_succeeds(db):
 _,slots,user,other,_=setup_data(db);slotid=slots[0].id;db.close();barrier=Barrier(2);engine=create_engine(settings.test_database_url);Sessions=sessionmaker(bind=engine,expire_on_commit=False)
 def run(uid):
  session=Sessions();barrier.wait()
  try: create_booking(session,uid,slotid);return 201
  except DomainError as exc:return exc.status_code
  finally:session.close()
 with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(run,[user.id,other.id]))
 assert sorted(results)==[201,409]
def test_reschedule_atomic_cancel_cutoff_and_privacy(client,db):
 _,slots,user,other,admin=setup_data(db);first=client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(user)).json();assert client.patch(f"/api/bookings/{first['id']}/reschedule",json={"new_slot_id":slots[1].id},headers=auth(user)).status_code==200;assert client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(other)).status_code==201
 assert client.get(f"/api/bookings/{first['id']}",headers=auth(other)).status_code==404;assert client.post(f"/api/bookings/{first['id']}/cancel",headers=auth(other)).status_code==404;assert client.patch(f"/api/bookings/{first['id']}/reschedule",json={"new_slot_id":slots[2].id},headers=auth(other)).status_code==404
 # Booking at the cutoff is denied for owner but cancellable by admin.
 near=Slot(service_id=slots[0].service_id,starts_at=datetime.now(timezone.utc)+timedelta(hours=1),ends_at=datetime.now(timezone.utc)+timedelta(hours=1,minutes=30));db.add(near);db.commit();db.refresh(near);near_booking=client.post("/api/bookings",json={"slot_id":near.id},headers=auth(other)).json();assert client.post(f"/api/bookings/{near_booking['id']}/cancel",headers=auth(other)).status_code==409;assert client.post(f"/api/bookings/{near_booking['id']}/cancel",headers=auth(admin)).status_code==200
def test_failed_reschedule_keeps_old_booking_and_cancel_frees_slot(client,db):
 _,slots,user,other,_=setup_data(db);booked=client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(user)).json();target=client.post("/api/bookings",json={"slot_id":slots[1].id},headers=auth(other)).json();assert client.patch(f"/api/bookings/{booked['id']}/reschedule",json={"new_slot_id":slots[1].id},headers=auth(user)).status_code==409;assert client.get(f"/api/bookings/{booked['id']}",headers=auth(user)).json()["slot_id"]==slots[0].id;assert client.post(f"/api/bookings/{booked['id']}/cancel",headers=auth(user)).status_code==200;assert client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(other)).status_code==201

def test_history_is_newest_first(client,db):
 _,slots,user,_,_=setup_data(db);first=client.post("/api/bookings",json={"slot_id":slots[0].id},headers=auth(user)).json();second=client.post("/api/bookings",json={"slot_id":slots[1].id},headers=auth(user)).json();history=client.get("/api/bookings/mine",headers=auth(user)).json()
 assert history["total"]==2 and [item["id"] for item in history["items"]]==[second["id"],first["id"]]

def test_concurrent_overlapping_bookings_for_same_user_are_serialized(db):
 _,slots,user,_,_=setup_data(db);start=slots[0].starts_at+timedelta(minutes=15);overlap=Slot(service_id=slots[0].service_id,starts_at=start,ends_at=start+timedelta(minutes=30));db.add(overlap);db.commit();db.refresh(overlap);slot_ids=[slots[0].id,overlap.id];user_id=user.id;db.close();barrier=Barrier(2);engine=create_engine(settings.test_database_url);Sessions=sessionmaker(bind=engine,expire_on_commit=False)
 def run(slotid):
  session=Sessions();barrier.wait()
  try: create_booking(session,user_id,slotid);return 201
  except DomainError as exc:return exc.status_code
  finally:session.close()
 with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(run,slot_ids))
 assert sorted(results)==[201,409]
