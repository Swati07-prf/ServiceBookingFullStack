import jwt
from datetime import datetime,timedelta,timezone
from app.config import settings
def test_register_normalizes_email_and_hides_hash(client):
 r=client.post("/api/auth/register",json={"email":"  New@Example.com ","full_name":" New User ","password":"StrongPass1"});assert r.status_code==201;assert r.json()["email"]=="new@example.com";assert r.json()["role"]=="user";assert "password_hash" not in r.json()
def test_duplicate_email_and_weak_password(client):
 data={"email":"dup@example.com","full_name":"Duplicate","password":"StrongPass1"};assert client.post("/api/auth/register",json=data).status_code==201;assert client.post("/api/auth/register",json=data).status_code==409
 data["email"]="weak@example.com";data["password"]="lettersonly";assert client.post("/api/auth/register",json=data).status_code==422
def test_login_me_wrong_password_and_missing_token(client,make_user):
 make_user(password="Correct123");r=client.post("/api/auth/login",json={"email":"USER@example.com","password":"Correct123"});assert r.status_code==200;token=r.json()["access_token"];assert client.get("/api/auth/me",headers={"Authorization":f"Bearer {token}"}).json()["email"]=="user@example.com";assert client.post("/api/auth/login",json={"email":"user@example.com","password":"wrongwrong1"}).status_code==401;assert client.get("/api/auth/me").status_code==401
def test_tampered_expired_tokens(client,make_user):
 user=make_user();assert client.get("/api/auth/me",headers={"Authorization":"Bearer broken.token.value"}).status_code==401;expired=jwt.encode({"sub":str(user.id),"exp":datetime.now(timezone.utc)-timedelta(minutes=1)},settings.jwt_secret,algorithm="HS256");assert client.get("/api/auth/me",headers={"Authorization":f"Bearer {expired}"}).status_code==401
def test_user_forbidden_admin_passes(client,make_user,token_for):
 user=make_user();admin=make_user(email="admin@example.com",role="admin");assert client.get("/api/admin/stats",headers={"Authorization":f"Bearer {token_for(user)}"}).status_code==403;assert client.get("/api/admin/stats",headers={"Authorization":f"Bearer {token_for(admin)}"}).status_code==200
