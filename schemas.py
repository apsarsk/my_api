from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    name:str
    email:str
    age:Optional[int]


class UserResponse(BaseModel):
    id:int
    name:str
    email:str
    age:int
    is_active:bool
    created_at:datetime

    class Config:
        from_attributes=True