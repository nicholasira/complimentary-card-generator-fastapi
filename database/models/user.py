
import uuid
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

from lib.util import generate_uuid

class UserBase(SQLModel):
    email: str = Field(index=True, unique=True)
    full_name: Optional[str] = None
    picture: Optional[str] = None

class User(UserBase, table=True):
    """Database model for a user."""
    
    id: Optional[str] = Field(default_factory=generate_uuid, primary_key=True, index=True)
    google_id: Optional[str] = Field(index=True, unique=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

class UserCreate(UserBase):
    google_id: str


class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime


class UserUpdate(SQLModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    picture: Optional[str] = None
    google_id: Optional[str] = None
    updated_at: Optional[datetime] = None