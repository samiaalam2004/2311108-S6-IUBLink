
from typing import Literal
from pydantic import BaseModel, Field


class GroupCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class GroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class GroupMemberAdd(BaseModel):
    user_id: int = Field(gt=0)
    role: Literal["member", "admin"] = "member"
