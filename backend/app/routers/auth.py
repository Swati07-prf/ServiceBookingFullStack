from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import LoginIn,TokenOut,UserCreate,UserOut
from app.security import DUMMY_HASH,create_access_token,hash_password,verify_password
router=APIRouter(prefix="/auth",tags=["auth"])
@router.post("/register",response_model=UserOut,status_code=status.HTTP_201_CREATED)
def register(payload:UserCreate,db:Session=Depends(get_db)):
    user=User(email=payload.email,full_name=payload.full_name,phone=payload.phone,password_hash=hash_password(payload.password),role="user");db.add(user)
    try: db.commit();db.refresh(user)
    except IntegrityError: db.rollback();raise HTTPException(409,"Email is already registered")
    return user
@router.post("/login",response_model=TokenOut)
def login(payload:LoginIn,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==payload.email)); verified=verify_password(payload.password,user.password_hash if user else DUMMY_HASH)
    if not user or not verified or not user.is_active: raise HTTPException(401,"Incorrect email or password")
    return {"access_token":create_access_token(user.id),"token_type":"bearer","user":user}
@router.get("/me",response_model=UserOut)
def me(user:User=Depends(get_current_user)): return user
