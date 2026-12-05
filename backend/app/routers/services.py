from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import require_admin
from app.models import Service
from app.schemas import ServiceCreate
router=APIRouter(prefix="/services",tags=["services"])
def output(s): return {"id":s.id,"name":s.name,"description":s.description,"duration_minutes":s.duration_minutes,"is_active":s.is_active}
@router.get("")
def list_services(db:Session=Depends(get_db)):
 return [output(s) for s in db.scalars(select(Service).where(Service.is_active.is_(True)).order_by(Service.name))]
@router.post("",status_code=201)
def create_service(payload:ServiceCreate,db:Session=Depends(get_db),admin=Depends(require_admin)):
 service=Service(name=payload.name.strip(),description=payload.description.strip(),duration_minutes=payload.duration_minutes);db.add(service)
 try: db.commit();db.refresh(service)
 except IntegrityError: db.rollback();raise HTTPException(409,"Service name already exists")
 return output(service)
