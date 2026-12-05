from datetime import date,datetime,time,timedelta,timezone
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BookingCreate,RescheduleIn
from app.services import booking_service
from app.services.errors import DomainError
router=APIRouter(prefix="/bookings",tags=["bookings"])
def call(fn,*args):
 try: return fn(*args)
 except DomainError as exc: raise HTTPException(exc.status_code,exc.detail)
def admin(user): return user.role=="admin"
@router.post("",status_code=201)
def create_booking(payload:BookingCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
 booking=call(booking_service.create_booking,db,user.id,payload.slot_id,payload.notes)
 return booking_service.booking_dict(booking)
@router.get("/mine")
def mine(status:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),db:Session=Depends(get_db),user:User=Depends(get_current_user)):
 if status and status not in {"confirmed","cancelled","completed"}: raise HTTPException(422,"Invalid booking status")
 return booking_service.list_bookings(db,user.id,status,page,page_size)
@router.get("/{booking_id}")
def get_one(booking_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
 booking=call(booking_service.get_booking,db,booking_id,user.id,admin(user));return booking_service.booking_dict(booking)
@router.patch("/{booking_id}/reschedule")
def reschedule(booking_id:int,payload:RescheduleIn,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
 booking=call(booking_service.reschedule_booking,db,booking_id,user.id,admin(user),payload.new_slot_id);return booking_service.booking_dict(booking)
@router.post("/{booking_id}/cancel")
def cancel(booking_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
 booking=call(booking_service.cancel_booking,db,booking_id,user.id,admin(user));return booking_service.booking_dict(booking)
