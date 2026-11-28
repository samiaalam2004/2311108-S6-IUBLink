from crud import group_crud
from fastapi import HTTPException
from crud import user_crud


def create_group(data: dict, user: dict):
    return group_crud.create_group(
        data["name"],
        data.get("description"),
        user["id"],
    )


def list_my_groups(user: dict):
    return group_crud.list_my_groups(user["id"])


def add_member(group_id: int, data: dict, current_user: dict):
    access = group_crud.get_member_access(
        group_id, current_user["id"]
    )

    if access is None:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this team"
        )

    permissions = access["permissions"] or {}

    if not (
        access["role"] == "owner"
        or (
            access["role"] == "admin"
            and permissions.get("manage_members", False)
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to add members"
        )

    if data["role"] == "admin" and access["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can assign admin role"
        )

    target = user_crud.get_by_id(data["user_id"])

    if target is None:
        raise HTTPException(status_code=404, detail="User not found")

    member = group_crud.add_member(
        group_id,
        data["user_id"],
        data["role"],
    )

    if member is None:
        raise HTTPException(
            status_code=409,
            detail="User is already a team member"
        )

    return member
