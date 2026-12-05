import hashlib, hmac, secrets
from datetime import datetime, timedelta, timezone
import jwt
from app.config import settings
DUMMY_HASH = "scrypt$16384$8$1$" + "0" * 32 + "$" + "0" * 128
def hash_password(password: str) -> str:
    salt=secrets.token_bytes(16); digest=hashlib.scrypt(password.encode(),salt=salt,n=2**14,r=8,p=1)
    return f"scrypt$16384$8$1${salt.hex()}${digest.hex()}"
def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm,n,r,p,salt_hex,digest_hex=encoded.split("$")
        if algorithm!="scrypt": return False
        actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt_hex),n=int(n),r=int(r),p=int(p))
        return hmac.compare_digest(actual.hex(),digest_hex)
    except (ValueError,TypeError): return False
def create_access_token(user_id: int) -> str:
    now=datetime.now(timezone.utc)
    return jwt.encode({"sub":str(user_id),"iat":now,"exp":now+timedelta(minutes=settings.jwt_minutes)},settings.jwt_secret,algorithm="HS256")
def decode_access_token(token: str) -> int:
    payload=jwt.decode(token,settings.jwt_secret,algorithms=["HS256"]); subject=payload.get("sub")
    if not subject or not subject.isdigit(): raise jwt.InvalidTokenError("Invalid subject")
    return int(subject)
