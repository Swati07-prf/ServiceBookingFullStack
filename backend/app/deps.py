import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import decode_access_token
bearer=HTTPBearer(auto_error=False)
def get_current_user(credentials:HTTPAuthorizationCredentials|None=Depends(bearer),db:Session=Depends(get_db))->User:
    if credentials is None: raise HTTPException(401,"Authentication required",headers={"WWW-Authenticate":"Bearer"})
    try: user_id=decode_access_token(credentials.credentials)
    except (jwt.PyJWTError,ValueError): raise HTTPException(401,"Invalid or expired token",headers={"WWW-Authenticate":"Bearer"})
    user=db.get(User,user_id)
    if not user or not user.is_active: raise HTTPException(401,"Invalid or inactive user",headers={"WWW-Authenticate":"Bearer"})
    return user
def require_admin(user:User=Depends(get_current_user))->User:
    if user.role!="admin": raise HTTPException(403,"Administrator access required")
    return user
