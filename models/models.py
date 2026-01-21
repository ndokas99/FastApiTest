from sqlalchemy.orm import relationship, Mapped
from sqlmodel import SQLModel, Field, ForeignKey, Relationship
from typing import Optional, List
from datetime import datetime, timezone


class User(SQLModel, table=True):
    id_: Optional[int] = Field(gt=0, default=None, primary_key=True)
    username: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=2, max_length=100)
    subject: str = Field(min_length=2, max_length=20)

    notes: List['Note'] = Relationship(back_populates='user', cascade_delete=True)


class Note(SQLModel, table=True):
    id_: Optional[int] = Field(gt=0, default=None, primary_key=True)
    msg: str = Field(min_length=4, max_length=100, nullable=False)
    date: datetime = Field(default=datetime.now(timezone.utc), nullable=False)
    owner_id: int = Field(foreign_key='user.id_')

    user: Optional[User] = Relationship(back_populates='notes')



class NoteRequest(SQLModel):
    msg: str


class PasswordRequest(SQLModel):
    old_password: str
    new_password: str


class CredRequest(SQLModel):
    username: str
    password: str


class UserResponse(SQLModel):
    id_: int
    username: str
    subject: str
    notes: list[Note]
