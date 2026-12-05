from datetime import datetime,timedelta,timezone
from app.models import Service,Slot,Booking
from app.security import hash_password
def setup_service(db,duration=30):
 s=Service(name="Consult",description="",duration_minutes=duration);db.add(s);db.commit();db.refresh(s);return s
def future_start(): return (datetime.now(timezone.utc)+timedelta(days=2)).replace(second=0,microsecond=0)
def admin_headers(client,email="admin@example.com",password="AdminPass123"):
 client.post("/api/auth/register",json={"email":email,"full_name":"Admin User","password":password}); user=client.post("/api/auth/login",json={"email":email,"password":password}).json(); user["user"]["role"]="admin"
 # register always user; set role in db helper is preferred for real auth tests
 return {"Authorization":f"Bearer {user['access_token']}"}
def test_list_available_filter_pagination_and_booked_disappears(client,db,make_user,token_for):
 s=setup_service(db);start=future_start(); slots=[Slot(service_id=s.id,starts_at=start+timedelta(hours=i),ends_at=start+timedelta(hours=i,minutes=30)) for i in range(3)];db.add_all(slots);user=make_user();db.add(Booking(user_id=user.id,slot_id=slots[0].id,status="confirmed"));db.commit()
 r=client.get("/api/slots",params={"service_id":s.id,"date_from":start.date().isoformat(),"date_to":start.date().isoformat(),"page":1,"page_size":1});assert r.status_code==200 and r.json()["total"]==2 and len(r.json()["items"])==1
 all_slots=client.get("/api/slots",params={"only_available":"false","page_size":10}).json();assert len(all_slots["items"])==3 and all_slots["items"][0]["is_available"] is False
def test_admin_slot_create_bulk_overlap_deactivate_delete(client,db,make_user,token_for):
 s=setup_service(db);admin=make_user(role="admin");h={"Authorization":f"Bearer {token_for(admin)}"};start=future_start()
 payload={"service_id":s.id,"starts_at":start.isoformat(),"ends_at":(start+timedelta(minutes=30)).isoformat()};created=client.post("/api/slots",json=payload,headers=h);assert created.status_code==201
 overlap={**payload,"starts_at":(start+timedelta(minutes=10)).isoformat(),"ends_at":(start+timedelta(minutes=40)).isoformat()};assert client.post("/api/slots",json=overlap,headers=h).status_code==409
 bulk=client.post("/api/slots/bulk",json={"service_id":s.id,"date_from":(start.date()+timedelta(days=1)).isoformat(),"date_to":(start.date()+timedelta(days=1)).isoformat(),"start_time":"09:00","end_time":"10:00"},headers=h);assert bulk.status_code==201 and bulk.json()["created"]==2
 patched=client.patch(f"/api/slots/{created.json()['id']}",json={"is_active":False},headers=h);assert patched.status_code==200 and patched.json()["is_active"] is False;assert client.delete(f"/api/slots/{created.json()['id']}",headers=h).status_code==204
def test_validation_admin_only_and_delete_with_booking(client,db,make_user,token_for):
 s=setup_service(db);user=make_user();h={"Authorization":f"Bearer {token_for(user)}"};start=future_start();payload={"service_id":s.id,"starts_at":start.isoformat(),"ends_at":(start+timedelta(minutes=30)).isoformat()};assert client.post("/api/slots",json=payload,headers=h).status_code==403
 admin=make_user(email="a@example.com",role="admin");ah={"Authorization":f"Bearer {token_for(admin)}"};bad={**payload,"starts_at":(datetime.now(timezone.utc)-timedelta(days=1)).isoformat()};assert client.post("/api/slots",json=bad,headers=ah).status_code==422
 slot=Slot(service_id=s.id,starts_at=start,ends_at=start+timedelta(minutes=30));db.add(slot);db.commit();db.refresh(slot);db.add(Booking(user_id=user.id,slot_id=slot.id));db.commit();assert client.delete(f"/api/slots/{slot.id}",headers=ah).status_code==409
