from typing import List, Annotated

from fastapi import APIRouter, status, Path, Query, Body, HTTPException, Depends
from sqlmodel import select, Session

from database.database import get_session
from models.models import UserResponse, User
from routers.login import get_current_user
from utils.utils import pw_hasher


admin_route = APIRouter(prefix='', tags=['admin'])

db_dependency = Annotated[Session, Depends(get_session)]
user_dependency = Annotated[dict[str, str], Depends(get_current_user)]

@admin_route.get('/users', status_code=status.HTTP_200_OK, response_model= List[UserResponse])
async def get_users(session: db_dependency):
    return session.exec(select(User)).all()


@admin_route.get('/user/{user_id:int}', status_code=status.HTTP_200_OK, response_model=UserResponse)
async def get_user(session: db_dependency, user_id: int = Path(gt=0)):
    user = session.exec(select(User).where(User.id_ == user_id)).first()
    if user:
        return user
    raise HTTPException(status_code=404, detail=f"User Id {user_id} not found")


@admin_route.get('/users_by/', status_code=status.HTTP_200_OK, response_model=list[UserResponse])
async def get_user_by_subject(session: db_dependency, subject:str = Query(default="")):
    if subject:
        return session.exec(select(User).where(User.subject == subject)).all()
    else:
        raise HTTPException(status_code=404, detail="Subject parameters not found")


@admin_route.post("/user/create", status_code=status.HTTP_201_CREATED)
async def create_user(session: db_dependency, user:User = Body()):
    user.password = pw_hasher.hash(user.password)

    session.add(user)
    session.commit()

    return {'detail': 'User created successfully.'}


@admin_route.delete("/user/delete/{user_id:int}", status_code=status.HTTP_200_OK)
async def delete_user_by_id(session: db_dependency, user_id: int = Path(gt=0)):
    user = session.exec(select(User).where(User.id_ == user_id)).first()
    if user:
        session.delete(user)
        session.commit()
        return {'detail': "User deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail=f"User id {user_id} not found")