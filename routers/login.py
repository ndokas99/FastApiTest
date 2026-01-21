from fastapi import APIRouter, Body, HTTPException
from fastapi.params import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
from starlette import status

from typing import Annotated
from jwt import encode, decode, PyJWTError
from argon2.exceptions import VerifyMismatchError

from utils.utils import pw_hasher, SECRET_KEY, ALGORITHM
from database.database import get_session
from models.models import User, CredRequest, PasswordRequest, UserResponse

login_route = APIRouter(prefix="/login", tags=['login'])
oauth_scheme = OAuth2PasswordBearer(tokenUrl="login/token")

db_dependency = Annotated[Session, Depends(get_session)]


def get_current_user(token: Annotated[str, oauth_scheme]):
    try:
        payload = decode(token, SECRET_KEY, ALGORITHM)
        username = payload.get('sub')

        if username is None:
            HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")

        return {'username': username}

    except PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Authentication error")

user_dependency = Annotated[dict[str, str], Depends(get_current_user)]

@login_route.post('/token', response_model=str)
def get_token(creds: CredRequest, session: db_dependency):
    user = session.exec(select(User).where(User.username == creds.username)).first()
    if not user:
        raise HTTPException(404, detail="Credentials not found")

    try:
        pw_hasher.verify(user.password, creds.password)
    except VerifyMismatchError:
        raise HTTPException(404, detail="User credentials not found")

    return encode({"sub": user.username}, SECRET_KEY, ALGORITHM)


@login_route.post('/get_user', response_model=UserResponse)
def get_user(user: user_dependency, session: db_dependency):
    user = session.exec(select(User).where(User.username == user['username'])).first()
    if not user:
        raise HTTPException(404, detail="Credentials not found")

    return user


@login_route.patch("/password")
def change_password(user: user_dependency, session: db_dependency, details: PasswordRequest=Body()):
    user = session.exec(select(User).where(User.username == user['username'])).first()
    if not user:
        raise HTTPException(404, detail="User credentials not found")

    try:
        pw_hasher.verify(user.password, details.old_password)
    except VerifyMismatchError:
        raise HTTPException(404, detail="User credentials not found")

    user.password = pw_hasher.hash(details.new_password)

    session.commit()

    return {'detail': "Password changed successfully."}


