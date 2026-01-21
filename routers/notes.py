from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Path, Body, Depends, HTTPException, status
from sqlmodel import Session, select

from database.database import get_session
from models.models import NoteRequest, Note, User
from routers.login import get_current_user

notes_route = APIRouter(prefix='/notes', tags=['notes'])

db_dependency = Annotated[Session, Depends(get_session)]
user_dependency = Annotated[dict[str, str], Depends(get_current_user)]

@notes_route.get('/', status_code=status.HTTP_200_OK)
def get_user_notes(user: user_dependency, session: db_dependency):
    curr_user = session.exec(select(User).where(User.username == user.get('username'))).first()
    if not curr_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not authorized")

    return curr_user.notes


@notes_route.get('/{date: str}', status_code=status.HTTP_200_OK)
def get_notes_on_date(user: user_dependency, session: db_dependency, date = Path(pattern=r"\d{1,2}/\d{1,2}/\d{4}")):
    curr_user = session.exec(select(User).where(User.username == user.get('username'))).first()
    if not curr_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not authorized")


@notes_route.post("/create", status_code=status.HTTP_201_CREATED)
def create(user: user_dependency, session: db_dependency, data: NoteRequest = Body()):
    curr_user = session.exec(select(User).where(User.username==user.get('username'))).first()
    if not curr_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not authorized")

    note = Note(
        msg=data.msg,
        date=datetime.now(timezone.utc),
        owner_id=curr_user.id_
    )

    session.add(note)
    session.commit()

    return {'detail': 'Note created successfully'}

@notes_route.delete("/delete/{note_id: int")
def delete(user: user_dependency, session: db_dependency, username = Path(), note_id = Path()):
    pass