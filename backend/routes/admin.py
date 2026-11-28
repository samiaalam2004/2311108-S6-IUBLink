
from typing import Literal

from fastapi import APIRouter, Depends, Request, Query

from auth.permissions import require_role, Role
from auth.request_info import get_client_info
from schemas.post import ReviewRequest
from schemas.user import UserBanRequest
from services import post_service, admin_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/posts")
def admin_posts(
    status: Literal["pending", "approved", "rejected"] = "pending",
    admin: dict = Depends(require_role(Role.ADMIN))
):
    return post_service.list_by_status(status)


@router.patch("/posts/{post_id}/review")
def review(
    post_id: int,
    body: ReviewRequest,
    admin: dict = Depends(require_role(Role.ADMIN))
):
    return post_service.review_post(
        post_id, body.status, body.review_note
    )


@router.get("/users")
def admin_users(
    search: str | None = None,
    role: Literal["user", "admin"] | None = None,
    banned: bool | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    admin: dict = Depends(require_role(Role.ADMIN))
):
    return admin_service.list_users(
        admin, search, role, banned, limit, offset
    )


@router.post("/users/{user_id}/ban")
def ban_user(
    user_id: int,
    body: UserBanRequest,
    request: Request,
    admin: dict = Depends(require_role(Role.ADMIN))
):
    ip, ua = get_client_info(request)

    return admin_service.ban_user(
        admin, user_id, body.reason, ip, ua
    )


@router.post("/users/{user_id}/unban")
def unban_user(
    user_id: int,
    request: Request,
    admin: dict = Depends(require_role(Role.ADMIN))
):
    ip, ua = get_client_info(request)

    return admin_service.unban_user(
        admin, user_id, ip, ua
    )
