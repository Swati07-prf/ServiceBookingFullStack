import re
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field, field_validator
class StrictModel(BaseModel):
    model_config=ConfigDict(extra="forbid")
class UserCreate(StrictModel):
    email:str=Field(min_length=3,max_length=254)
    full_name:str=Field(min_length=2,max_length=100)
    phone:str|None=Field(default=None,max_length=20)
    password:str=Field(min_length=8,max_length=128)
    @field_validator("email")
    @classmethod
    def valid_email(cls,v):
        v=v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",v): raise ValueError("Invalid email address")
        return v
    @field_validator("full_name")
    @classmethod
    def name_trim(cls,v):
        v=v.strip()
        if len(v)<2: raise ValueError("Name must contain at least 2 characters")
        return v
    @field_validator("phone")
    @classmethod
    def phone_valid(cls,v):
        if v is not None:
            v=v.strip()
            if not 7<=len(v)<=20 or not re.fullmatch(r"[0-9+\- ]+",v): raise ValueError("Invalid phone number")
        return v
    @field_validator("password")
    @classmethod
    def strong_password(cls,v):
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v): raise ValueError("Password must contain a letter and a digit")
        return v
class UserOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; email:str; full_name:str; phone:str|None; role:str; is_active:bool; created_at:datetime
class LoginIn(StrictModel):
    email:str; password:str
    @field_validator("email")
    @classmethod
    def normalize_email(cls,v):
        v=v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",v): raise ValueError("Invalid email address")
        return v
class TokenOut(BaseModel):
    access_token:str; token_type:str="bearer"; user:UserOut
class SlotCreate(StrictModel):
    service_id:int=Field(gt=0); starts_at:datetime; ends_at:datetime
    @field_validator("starts_at","ends_at")
    @classmethod
    def utc_datetime(cls,v):
        if v.tzinfo is None or v.utcoffset() is None: raise ValueError("Datetime must include a timezone")
        return v.astimezone(timezone.utc)
class ServiceCreate(StrictModel):
    name:str=Field(min_length=2,max_length=100); description:str=Field(default="",max_length=2000); duration_minutes:int=Field(ge=5,le=240)
    @field_validator("name")
    @classmethod
    def trim_name(cls,v):
        v=v.strip()
        if len(v)<2: raise ValueError("Name must contain at least 2 characters")
        return v
class BookingCreate(StrictModel):
    slot_id:int=Field(gt=0); notes:str|None=Field(default=None,max_length=500)
    @field_validator("notes")
    @classmethod
    def trim_notes(cls,v): return v.strip() if v is not None else v
class RescheduleIn(StrictModel):
    new_slot_id:int=Field(gt=0)

from datetime import date, time
class SlotBulk(StrictModel):
    service_id:int=Field(gt=0)
    date_from:date
    date_to:date
    start_time:time
    end_time:time
class SlotActive(StrictModel):
    is_active:bool

class ServiceOut(BaseModel):
    id:int; name:str; description:str; duration_minutes:int; is_active:bool
