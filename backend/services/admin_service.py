
from fastapi import HTTPException
from crud import user_crud, session_crud, audit_crud


def list_users(admin, search=None, role=None, banned=None,
               limit=20, offset=0):
    return user_crud.list_users(
        search=search,
        role=role,
        banned=banned,
        limit=limit,
        offset=offset,
    )


def ban_user(admin, user_id, reason, ip, ua):
    target = user_crud.get_by_id(user_id)

    if target is None:
        raise HTTPException(status_code=404, detail="User not found")

    if target["id"] == admin["id"]:
        raise HTTPException(
            status_code=403,
            detail="You cannot ban your own account"
        )

    if target["role"] == "admin":
        raise HTTPException(
            status_code=403,
            detail="You cannot ban another admin"
        )

    if target["is_banned"]:
        raise HTTPException(status_code=409, detail="User is already banned")

    updated = user_crud.update_ban_status(
        user_id, True, reason
    )

    if not updated:
        raise HTTPException(status_code=409, detail="Could not ban user")

    session_crud.revoke_all_for_user(user_id)

    audit_crud.log(
        admin["id"], admin["email"], "user_banned",
        ip, ua, details=f"user_id={user_id}; reason={reason}"
    )

    return {"message": "User banned successfully"}


def unban_user(admin, user_id, ip, ua):
    target = user_crud.get_by_id(user_id)

    if target is None:
        raise HTTPException(status_code=404, detail="User not found")

    if target["role"] != "user":
        raise HTTPException(
            status_code=403,
            detail="Only normal users can be unbanned"
        )

    if not target["is_banned"]:
        raise HTTPException(status_code=409, detail="User is not banned")

    updated = user_crud.update_ban_status(user_id, False, None)

    if not updated:
        raise HTTPException(status_code=409, detail="Could not unban user")

    audit_crud.log(
        admin["id"], admin["email"], "user_unbanned",
        ip, ua, details=f"user_id={user_id}"
    )

    return {"message": "User unbanned successfully"}
