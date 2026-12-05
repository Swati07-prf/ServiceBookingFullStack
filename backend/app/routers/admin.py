from datetime import date,datetime,time,timedelta,timezone
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy import func,select
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import require_admin
from app.models import Booking,Slot
from app.services import booking_service
from app.services import slot_service
from app.services.errors import DomainError
router=APIRouter(prefix="/admin",tags=["admin"],dependencies=[Depends(require_admin)])
def call(fn,*args):
 try: return fn(*args)
 except DomainError as exc: raise HTTPException(exc.status_code,exc.detail)
@router.get("/bookings")
def list_all_bookings(status:str|None=None,date_from:date|None=None,date_to:date|None=None,user_email:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
 if status and status not in {"confirmed","cancelled","completed"}: raise HTTPException(422,"Invalid booking status")
 if date_from and date_to and date_from>date_to: raise HTTPException(422,"date_from must be on or before date_to")
 lower=datetime.combine(date_from,time.min,tzinfo=timezone.utc) if date_from else None
 upper=datetime.combine(date_to+timedelta(days=1),time.min,tzinfo=timezone.utc) if date_to else None
 return booking_service.list_bookings(db,None,status,page,page_size,lower,upper,user_email)
@router.get("/slots")
def list_admin_slots(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
 return slot_service.list_admin_slots(db,page,page_size)
@router.post("/bookings/{booking_id}/complete")
def complete(booking_id:int,db:Session=Depends(get_db)):
 booking=call(booking_service.complete_booking,db,booking_id);return booking_service.booking_dict(booking)
@router.post("/bookings/{booking_id}/cancel")
def cancel(booking_id:int,admin=Depends(require_admin),db:Session=Depends(get_db)):
 booking=call(booking_service.cancel_booking,db,booking_id,admin.id,True);return booking_service.booking_dict(booking)
@router.get("/stats")
def stats(db:Session=Depends(get_db)):
 now=datetime.now(timezone.utc);today=now.date();start=datetime.combine(today,time.min,tzinfo=timezone.utc);end=start+timedelta(days=1)
 rows=db.execute(select(Booking.status,func.count()).group_by(Booking.status)).all();counts={s:c for s,c in rows}
 active_today=db.scalar(select(func.count(Slot.id)).where(Slot.is_active.is_(True),Slot.starts_at>=start,Slot.starts_at<end)) or 0
 booked_today=db.scalar(select(func.count(Booking.id)).join(Slot,Booking.slot_id==Slot.id).where(Booking.status=="confirmed",Slot.starts_at>=start,Slot.starts_at<end)) or 0
 upcoming=db.scalar(select(func.count(Booking.id)).join(Slot,Booking.slot_id==Slot.id).where(Booking.status=="confirmed",Slot.starts_at>=now,Slot.starts_at<end)) or 0
 return {"counts":{key:counts.get(key,0) for key in ("confirmed","cancelled","completed")},"upcoming_today":upcoming,"utilisation":round(booked_today/active_today,4) if active_today else 0.0,"slots_today":active_today,"booked_slots_today":booked_today}
