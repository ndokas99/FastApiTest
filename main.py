from fastapi import FastAPI, Body, HTTPException, Query, Path
from starlette import status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()


class User:
    id_: int
    name: str
    age: int
    subject: str

    def __init__(self, id_, name, age, subject):
        self.id_ = id_
        self.name = name
        self.age = age
        self.subject = subject


class UserModel(BaseModel):
    id_: Optional[int] = Field(gt=0, default=None)
    name: str = Field(min_length=2, max_length=100, pattern=r"[a-zA-Z]+$")
    age: int = Field(gt=13)
    subject: str = Field(min_length=2, max_length=20)


users = [
    User(id_=1, name="Kuda", age=12, subject="Maths"),
    User(id_=2, name="Nico", age=13, subject="English"),
    User(id_=3, name="Pana", age=12, subject="English")
]

@app.get('/users', status_code=status.HTTP_200_OK)
async def get_users():
    return users


@app.get('/user/{user_id:int}', status_code=status.HTTP_200_OK)
async def get_user(user_id: int = Path(gt=0)):
    for user in users:
        if user.id_ == user_id:
            return user
    raise HTTPException(status_code=404, detail=f"User Id {user_id} not found")


@app.get('/users_by/', status_code=status.HTTP_200_OK)
async def get_users_by_age(age:int = Query(default=0, gt=13), subject:str = Query(default="")):
    if age and subject:
        return [
            user for user in users if (user.age == age and user.subject == subject)
        ]
    elif age:
        return [user for user in users if user.age == age]
    elif subject:
        return [user for user in users if user.subject == subject]
    else:
        raise HTTPException(status_code=404, detail="Users with parameters not found")


@app.post("/user/create", status_code=status.HTTP_201_CREATED)
async def create_user(user:UserModel = Body()):
    users.append(
        generate_id(
            User(**user.model_dump())
        )
    )
    return {'detail': 'User created successfully.'}


def generate_id(user) -> User:
    user.id_ = len(users) + 1 if users else 1
    return user


@app.delete("/user/delete/{user_id:int}", status_code=status.HTTP_200_OK)
async def delete_user_by_id(user_id: int = Path(gt=0)):
    for i in range(len(users)):
        if users[i].id_ == user_id:
            users.pop(i)
            return {'detail': "User deleted successfully"}

    raise HTTPException(status_code=404, detail=f"User id {user_id} not found")


