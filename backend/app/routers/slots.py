from datetime import date,time
from fastapi import APIRouter,Body,Depends,HTTPException,Query,Response
from pydantic import Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import require_admin
from app.schemas import SlotCreate,StrictModel
from app.services import slot_service
from app.services.errors import DomainError
router=APIRouter(prefix="/slots",tags=["slots"])
class BulkSlots(StrictModel):
 service_id:int=Field(gt=0)
 date_from:date;date_to:date;start_time:time;end_time:time
class SlotActive(StrictModel): is_active:bool
def call(fn,*args):
 try: return fn(*args)
 except DomainError as exc: raise HTTPException(exc.status_code,exc.detail)
@router.get("")
def list_slots(service_id:int|None=Query(default=None,gt=0),date_from:date|None=None,date_to:date|None=None,only_available:bool=True,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
 return call(slot_service.list_slots,db,service_id,date_from,date_to,only_available,page,page_size)
@router.post("",status_code=201)
def create_slot(payload:SlotCreate,db:Session=Depends(get_db),admin=Depends(require_admin)):
 return call(slot_service.create_slot,db,payload.service_id,payload.starts_at,payload.ends_at)
@router.post("/bulk",status_code=201)
def bulk_slots(payload:BulkSlots,db:Session=Depends(get_db),admin=Depends(require_admin)):
 return call(slot_service.generate_slots,db,payload.service_id,payload.date_from,payload.date_to,payload.start_time,payload.end_time)
@router.patch("/{slot_id}")
def patch_slot(slot_id:int,payload:SlotActive,db:Session=Depends(get_db),admin=Depends(require_admin)):
 return call(slot_service.set_slot_active,db,slot_id,payload.is_active)
@router.delete("/{slot_id}",status_code=204)
def remove_slot(slot_id:int,db:Session=Depends(get_db),admin=Depends(require_admin)):
 call(slot_service.delete_slot,db,slot_id);return Response(status_code=204)
