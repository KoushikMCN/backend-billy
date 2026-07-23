from pydantic import BaseModel

class User(BaseModel):
    id: str
    name: str

    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    name: str

class UserIdsRequest(BaseModel):
    user_ids: list[str]