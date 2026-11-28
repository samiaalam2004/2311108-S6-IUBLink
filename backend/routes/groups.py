
from fastapi import APIRouter, Depends

from auth.permissions import get_current_user
from schemas.group import GroupCreate, GroupMemberAdd
from services import group_service

router = APIRouter(prefix="/api/groups", tags=["groups"])


@router.post("", status_code=201)
def create_group(
    body: GroupCreate,
    user: dict = Depends(get_current_user),
):
    return group_service.create_group(body.model_dump(), user)


@router.get("")
def my_groups(user: dict = Depends(get_current_user)):
    return group_service.list_my_groups(user)


@router.post("/{group_id}/members", status_code=201)
def add_group_member(
    group_id: int,
    body: GroupMemberAdd,
    user: dict = Depends(get_current_user),
):
    return group_service.add_member(
        group_id,
        body.model_dump(),
        user,
    )