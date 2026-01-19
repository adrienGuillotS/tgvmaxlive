from pydantic import BaseModel, EmailStr
from typing import List, Optional

class TimeRange(BaseModel):
    start: str
    end: str

class MonitorConfig(BaseModel):
    origin: str
    destination: str
    dates: List[str]
    time_range: TimeRange
    notification_type: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    check_interval: int = 180

class TrainProposal(BaseModel):
    arr: str
    count: int
    dep: str
    dest: str
    num: str
    orig: str
    type: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    picture: Optional[str] = None
