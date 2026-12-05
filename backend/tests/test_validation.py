from datetime import datetime,timedelta,timezone
from app.models import Service,Slot,User
from app.security import create_access_token,hash_password
def auth(u):return {"Authorization":f"Bearer {create_access_token(u.id)}"}
def test_registration_field_rules_unknown_fields_and_malformed_json(client):
 base={"email":"bad","full_name":"X","password":"weak"};assert client.post("/api/auth/register",json=base).status_code==422
 valid={"email":"valid@example.com","full_name":"Valid User","password":"StrongPass1"};assert client.post("/api/auth/register",json={**valid,"extra":"no"}).status_code==422
 assert client.post("/api/auth/register",content="{bad",headers={"Content-Type":"application/json"}).status_code==422
 assert client.post("/api/auth/register",json={**valid,"phone":"abcde!!!"}).status_code==422
 assert client.post("/api/auth/register",json={**valid,"email":" valid@example.com ","full_name":" Valid Name "}).status_code==201
def test_slot_datetime_unknown_fields_and_query_validation(client,db):
 s=Service(name="Therapy",description="",duration_minutes=30);db.add(s);u=User(email="admin@example.com",full_name="Admin User",password_hash=hash_password("Admin123"),role="admin");db.add(u);db.commit();h=auth(u);start=datetime.now(timezone.utc)+timedelta(days=2)
 naive={"service_id":s.id,"starts_at":start.replace(tzinfo=None).isoformat(),"ends_at":(start+timedelta(minutes=30)).replace(tzinfo=None).isoformat()};assert client.post("/api/slots",json=naive,headers=h).status_code==422
 good={"service_id":s.id,"starts_at":start.isoformat(),"ends_at":(start+timedelta(minutes=30)).isoformat()};assert client.post("/api/slots",json={**good,"unknown":True},headers=h).status_code==422
 assert client.get("/api/slots?page=0").status_code==422;assert client.get("/api/slots?page_size=101").status_code==422;assert client.get("/api/slots?date_from=2030-01-02&date_to=2030-01-01").status_code==422
def test_booking_notes_and_admin_filters_validation(client,db):
 service=Service(name="Service",description="",duration_minutes=30);db.add(service);u=User(email="user@example.com",full_name="Valid User",password_hash=hash_password("User12345"));db.add(u);db.commit();start=datetime.now(timezone.utc)+timedelta(days=2);slot=Slot(service_id=service.id,starts_at=start,ends_at=start+timedelta(minutes=30));db.add(slot);db.commit();db.refresh(slot)
 assert client.post("/api/bookings",json={"slot_id":slot.id,"notes":"x"*501},headers=auth(u)).status_code==422;assert client.post("/api/bookings",json={"slot_id":0},headers=auth(u)).status_code==422
 assert client.get("/api/admin/bookings?page_size=101",headers=auth(u)).status_code==403
