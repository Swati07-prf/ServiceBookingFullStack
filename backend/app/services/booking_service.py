from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from app.config import settings
from app.models import Booking, Slot, User
from app.services.errors import DomainError

def booking_dict(booking:Booking):
    slot=booking.slot;service=slot.service
    return {"id":booking.id,"user_id":booking.user_id,"slot_id":booking.slot_id,"status":booking.status,"notes":booking.notes,"created_at":booking.created_at,"updated_at":booking.updated_at,"cancelled_at":booking.cancelled_at,"slot":{"id":slot.id,"service_id":service.id,"service_name":service.name,"starts_at":slot.starts_at,"ends_at":slot.ends_at,"is_active":slot.is_active}}

def _confirmed_overlap(db:Session,user_id:int,slot:Slot,exclude_booking_id:int|None=None)->bool:
    query=select(Booking.id).join(Slot,Booking.slot_id==Slot.id).where(Booking.user_id==user_id,Booking.status=="confirmed",Slot.starts_at<slot.ends_at,Slot.ends_at>slot.starts_at)
    if exclude_booking_id: query=query.where(Booking.id!=exclude_booking_id)
    return db.scalar(query.limit(1)) is not None

def create_booking(db:Session,user_id:int,slot_id:int,notes:str|None=None)->Booking:
    db.scalar(select(User.id).where(User.id==user_id).with_for_update())
    slot=db.scalar(select(Slot).where(Slot.id==slot_id).with_for_update())
    if not slot: raise DomainError(404,"Slot not found")
    if not slot.is_active or slot.starts_at<=datetime.now(timezone.utc): raise DomainError(409,"Slot is not available")
    if db.scalar(select(Booking.id).where(Booking.slot_id==slot_id,Booking.status=="confirmed").limit(1)): raise DomainError(409,"Slot is already booked")
    if _confirmed_overlap(db,user_id,slot): raise DomainError(409,"You already have a confirmed booking that overlaps this time")
    booking=Booking(user_id=user_id,slot_id=slot.id,status="confirmed",notes=notes);db.add(booking)
    try: db.commit()
    except IntegrityError: db.rollback();raise DomainError(409,"Slot is already booked")
    db.refresh(booking);return db.scalar(select(Booking).options(joinedload(Booking.slot).joinedload(Slot.service)).where(Booking.id==booking.id))

def _get_authorized_booking(db:Session,booking_id:int,user_id:int,is_admin:bool)->Booking:
    booking=db.scalar(select(Booking).options(joinedload(Booking.slot).joinedload(Slot.service)).where(Booking.id==booking_id).with_for_update(of=Booking))
    if not booking or (not is_admin and booking.user_id!=user_id): raise DomainError(404,"Booking not found")
    return booking

def cancel_booking(db:Session,booking_id:int,user_id:int,is_admin:bool)->Booking:
    booking=_get_authorized_booking(db,booking_id,user_id,is_admin)
    if booking.status!="confirmed": raise DomainError(409,"Booking is not confirmed")
    if not is_admin and booking.slot.starts_at<=datetime.now(timezone.utc)+timedelta(hours=settings.cancel_cutoff_hours): raise DomainError(409,"Cancellation is not allowed within the cancellation cutoff")
    booking.status="cancelled";booking.cancelled_at=datetime.now(timezone.utc);booking.updated_at=booking.cancelled_at
    db.commit();db.refresh(booking)
    return db.scalar(select(Booking).options(joinedload(Booking.slot).joinedload(Slot.service)).where(Booking.id==booking.id))

def reschedule_booking(db:Session,booking_id:int,user_id:int,is_admin:bool,new_slot_id:int)->Booking:
    owner_id=db.scalar(select(Booking.user_id).where(Booking.id==booking_id))
    if owner_id is None or (not is_admin and owner_id!=user_id): raise DomainError(404,"Booking not found")
    db.scalar(select(User.id).where(User.id==owner_id).with_for_update())
    booking=_get_authorized_booking(db,booking_id,user_id,is_admin)
    if booking.status!="confirmed": raise DomainError(409,"Only confirmed bookings can be rescheduled")
    old_slot=booking.slot
    if not is_admin and old_slot.starts_at<=datetime.now(timezone.utc)+timedelta(hours=settings.cancel_cutoff_hours): raise DomainError(409,"Rescheduling is not allowed within the cancellation cutoff")
    if new_slot_id==old_slot.id: raise DomainError(409,"Choose a different slot")
    locked=list(db.scalars(select(Slot).where(Slot.id.in_([old_slot.id,new_slot_id])).order_by(Slot.id).with_for_update()))
    new_slot=next((slot for slot in locked if slot.id==new_slot_id),None)
    if new_slot is None: raise DomainError(404,"New slot not found")
    if new_slot.service_id!=old_slot.service_id: raise DomainError(409,"Rescheduling requires the same service")
    if not new_slot.is_active or new_slot.starts_at<=datetime.now(timezone.utc): raise DomainError(409,"New slot is not available")
    if db.scalar(select(Booking.id).where(Booking.slot_id==new_slot_id,Booking.status=="confirmed",Booking.id!=booking.id).limit(1)): raise DomainError(409,"New slot is already booked")
    if _confirmed_overlap(db,booking.user_id,new_slot,booking.id): raise DomainError(409,"You already have a confirmed booking that overlaps this time")
    booking.slot_id=new_slot_id;booking.updated_at=datetime.now(timezone.utc)
    try: db.commit()
    except IntegrityError: db.rollback();raise DomainError(409,"New slot is already booked")
    db.refresh(booking)
    return db.scalar(select(Booking).options(joinedload(Booking.slot).joinedload(Slot.service)).where(Booking.id==booking.id))

def get_booking(db:Session,booking_id:int,user_id:int,is_admin:bool)->Booking:
    return _get_authorized_booking(db,booking_id,user_id,is_admin)

def list_bookings(db:Session,user_id:int|None,status:str|None,page:int,page_size:int, date_from=None,date_to=None,user_email=None):
    from app.models import User
    query=select(Booking).join(Slot,Booking.slot_id==Slot.id).options(joinedload(Booking.slot).joinedload(Slot.service),joinedload(Booking.user))
    if user_id is not None: query=query.where(Booking.user_id==user_id)
    if status: query=query.where(Booking.status==status)
    if date_from is not None: query=query.where(Slot.starts_at>=date_from)
    if date_to is not None: query=query.where(Slot.starts_at<date_to)
    if user_email: query=query.join(User,Booking.user_id==User.id).where(User.email.ilike(f"%{user_email.strip()}%"))
    total=db.scalar(select(__import__('sqlalchemy').func.count()).select_from(query.subquery())) or 0
    rows=list(db.scalars(query.order_by(Booking.created_at.desc(),Booking.id.desc()).offset((page-1)*page_size).limit(page_size)).unique())
    items=[]
    for booking in rows:
        data=booking_dict(booking)
        if booking.user: data["user"]={"id":booking.user.id,"email":booking.user.email,"full_name":booking.user.full_name}
        items.append(data)
    return {"items":items,"total":total,"page":page,"page_size":page_size}

def complete_booking(db:Session,booking_id:int)->Booking:
    booking=db.scalar(select(Booking).where(Booking.id==booking_id).with_for_update())
    if not booking: raise DomainError(404,"Booking not found")
    if booking.status!="confirmed": raise DomainError(409,"Only confirmed bookings can be completed")
    booking.status="completed";booking.updated_at=datetime.now(timezone.utc);db.commit();db.refresh(booking)
    return db.scalar(select(Booking).options(joinedload(Booking.slot).joinedload(Slot.service)).where(Booking.id==booking.id))
