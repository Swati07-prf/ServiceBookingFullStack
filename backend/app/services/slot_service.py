from datetime import date, datetime, time, timedelta, timezone
from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from app.models import Booking, Service, Slot
from app.services.errors import DomainError

def _assert_valid_range(start:datetime,end:datetime,service:Service):
    now=datetime.now(timezone.utc)
    if start <= now: raise DomainError(422,"Slots cannot be created in the past")
    if end <= start: raise DomainError(422,"ends_at must be later than starts_at")
    if int((end-start).total_seconds()) != service.duration_minutes*60: raise DomainError(422,"Slot length must match the service duration")

def _assert_no_overlap(db:Session,service_id:int,start:datetime,end:datetime,exclude_id:int|None=None):
    query=select(Slot.id).where(Slot.service_id==service_id,Slot.starts_at<end,Slot.ends_at>start)
    if exclude_id is not None: query=query.where(Slot.id!=exclude_id)
    if db.scalar(query.limit(1)): raise DomainError(409,"Slot overlaps another slot for this service")

def create_slot(db:Session,service_id:int,starts_at:datetime,ends_at:datetime)->Slot:
    service=db.scalar(select(Service).where(Service.id==service_id).with_for_update())
    if not service or not service.is_active: raise DomainError(404,"Active service not found")
    _assert_valid_range(starts_at,ends_at,service);_assert_no_overlap(db,service_id,starts_at,ends_at)
    slot=Slot(service_id=service_id,starts_at=starts_at,ends_at=ends_at);db.add(slot)
    try: db.commit();db.refresh(slot)
    except IntegrityError: db.rollback();raise DomainError(409,"Slot conflicts with an existing slot")
    return slot

def generate_slots(db:Session,service_id:int,date_from:date,date_to:date,start_time:time,end_time:time)->dict:
    if date_from>date_to: raise DomainError(422,"date_from must be on or before date_to")
    if date_from<datetime.now(timezone.utc).date(): raise DomainError(422,"Slots cannot be generated in the past")
    if (date_to-date_from).days>90: raise DomainError(422,"Date range cannot exceed 90 days")
    if end_time<=start_time: raise DomainError(422,"end_time must be after start_time")
    service=db.scalar(select(Service).where(Service.id==service_id).with_for_update())
    if not service or not service.is_active: raise DomainError(404,"Active service not found")
    duration=timedelta(minutes=service.duration_minutes);created=0;skipped=0
    day=date_from
    while day<=date_to:
        cursor=datetime.combine(day,start_time,tzinfo=timezone.utc);window_end=datetime.combine(day,end_time,tzinfo=timezone.utc)
        while cursor+duration<=window_end:
            if cursor<=datetime.now(timezone.utc): skipped+=1
            elif db.scalar(select(Slot.id).where(Slot.service_id==service_id,Slot.starts_at<cursor+duration,Slot.ends_at>cursor).limit(1)): skipped+=1
            else:
                db.add(Slot(service_id=service_id,starts_at=cursor,ends_at=cursor+duration));created+=1
            cursor+=duration
        day+=timedelta(days=1)
    try: db.commit()
    except IntegrityError: db.rollback();raise DomainError(409,"Generated slots conflict with existing slots")
    return {"created":created,"skipped":skipped}

def list_slots(db:Session,service_id:int|None,date_from:date|None,date_to:date|None,only_available:bool,page:int,page_size:int):
    if date_from and date_to and date_from>date_to: raise DomainError(422,"date_from must be on or before date_to")
    now=datetime.now(timezone.utc)
    query=select(Slot).options(joinedload(Slot.service)).where(Slot.is_active.is_(True),Slot.starts_at>now)
    if service_id is not None: query=query.where(Slot.service_id==service_id)
    if date_from: query=query.where(Slot.starts_at>=datetime.combine(date_from,time.min,tzinfo=timezone.utc))
    if date_to: query=query.where(Slot.starts_at<datetime.combine(date_to+timedelta(days=1),time.min,tzinfo=timezone.utc))
    if only_available: query=query.where(~select(Booking.id).where(Booking.slot_id==Slot.id,Booking.status=="confirmed").exists())
    total=db.scalar(select(__import__('sqlalchemy').func.count()).select_from(query.subquery())) or 0
    slots=list(db.scalars(query.order_by(Slot.starts_at).offset((page-1)*page_size).limit(page_size)).unique())
    items=[]
    for slot in slots:
        booked=db.scalar(select(Booking.id).where(Booking.slot_id==slot.id,Booking.status=="confirmed").limit(1)) is not None
        items.append({"id":slot.id,"service_id":slot.service_id,"service_name":slot.service.name,"duration_minutes":slot.service.duration_minutes,"starts_at":slot.starts_at,"ends_at":slot.ends_at,"is_active":slot.is_active,"is_available":not booked})
    return {"items":items,"total":total,"page":page,"page_size":page_size}

def set_slot_active(db:Session,slot_id:int,is_active:bool):
    slot=db.scalar(select(Slot).where(Slot.id==slot_id).with_for_update())
    if not slot: raise DomainError(404,"Slot not found")
    slot.is_active=is_active;retained=db.scalar(select(Booking.id).where(Booking.slot_id==slot.id,Booking.status=="confirmed").limit(1)) is not None
    db.commit();db.refresh(slot)
    return {"id":slot.id,"service_id":slot.service_id,"starts_at":slot.starts_at,"ends_at":slot.ends_at,"is_active":slot.is_active,"confirmed_booking_retained":bool(retained and not is_active)}

def list_admin_slots(db:Session,page:int,page_size:int):
    now=datetime.now(timezone.utc)
    query=select(Slot).options(joinedload(Slot.service)).where(Slot.starts_at>now)
    total=db.scalar(select(__import__('sqlalchemy').func.count()).select_from(query.subquery())) or 0
    slots=list(db.scalars(query.order_by(Slot.starts_at).offset((page-1)*page_size).limit(page_size)).unique())
    items=[]
    for slot in slots:
        booked=db.scalar(select(Booking.id).where(Booking.slot_id==slot.id,Booking.status=="confirmed").limit(1)) is not None
        items.append({"id":slot.id,"service_id":slot.service_id,"service_name":slot.service.name,"duration_minutes":slot.service.duration_minutes,"starts_at":slot.starts_at,"ends_at":slot.ends_at,"is_active":slot.is_active,"is_available":slot.is_active and not booked})
    return {"items":items,"total":total,"page":page,"page_size":page_size}

def delete_slot(db:Session,slot_id:int):
    slot=db.scalar(select(Slot).where(Slot.id==slot_id).with_for_update())
    if not slot: raise DomainError(404,"Slot not found")
    if db.scalar(select(Booking.id).where(Booking.slot_id==slot_id).limit(1)): raise DomainError(409,"Cannot delete a slot that has bookings")
    db.delete(slot);db.commit()
