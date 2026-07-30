from pydantic import BaseModel, ConfigDict

class MemberAssign(BaseModel):
    user_id: str

class MemberResponse(BaseModel):
    user_id: str
    name: str

    model_config = ConfigDict(from_attributes=True)

class MemberListResponse(BaseModel):
    members: list[MemberResponse]

class Member(BaseModel):
    user_id: str
    room_id: str
