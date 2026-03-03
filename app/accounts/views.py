from __future__ import annotations

import logging

from django.core.exceptions import ValidationError
from django.http import HttpRequest
from ninja import Router

from core.enums import UserRole
from core.permissions import require_role

from .auth import JWTAuth
from .schemas import (
    AccessTokenOut,
    ChangePasswordIn,
    ErrorOut,
    LoginIn,
    LogoutIn,
    MessageOut,
    PasswordResetConfirmIn,
    PasswordResetRequestIn,
    RefreshTokenIn,
    RegisterIn,
    TokenPairOut,
    UserOut,
    VerifyEmailIn,
)
from .services import AuthService

logger = logging.getLogger(__name__)

# JWTAuth applied at router level — all routes protected by default
# Public routes override with auth=None
router = Router(tags=["Authentication"], auth=JWTAuth())


def _err(exc: ValidationError) -> str:
    if hasattr(exc, "messages"):
        return " ".join(exc.messages)
    return str(exc)




@router.post("/register", response={201: UserOut, 400: ErrorOut}, auth=None)
def register(request: HttpRequest, payload: RegisterIn):
    try:
        user = AuthService.register_user(payload.username,payload.email, payload.password, payload.role)
        return 201, user
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


@router.post("/login", response={200: TokenPairOut, 401: ErrorOut}, auth=None)
def login(request: HttpRequest, payload: LoginIn):
    try:
        result = AuthService.authenticate(payload.login, payload.password)
        return 200, TokenPairOut(access=result["access"], refresh=result["refresh"], user=result["user"])
    except ValidationError as exc:
        return 401, ErrorOut(detail=_err(exc))


@router.post("/verify-email", response={200: MessageOut, 400: ErrorOut}, auth=None)
def verify_email(request: HttpRequest, payload: VerifyEmailIn):
    try:
        AuthService.verify_email(payload.token)
        return 200, MessageOut(message="Email verified successfully.")
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


@router.post("/refresh", response={200: AccessTokenOut, 401: ErrorOut}, auth=None)
def refresh_token(request: HttpRequest, payload: RefreshTokenIn):
    try:
        access = AuthService.refresh_access_token(payload.refresh)
        return 200, AccessTokenOut(access=access)
    except ValidationError as exc:
        return 401, ErrorOut(detail=_err(exc))


@router.post("/password-reset/request", response={200: MessageOut}, auth=None)
def password_reset_request(request: HttpRequest, payload: PasswordResetRequestIn):
    AuthService.generate_password_reset_token(payload.email)
    return 200, MessageOut(message="If this email is registered, a reset link has been sent.")


@router.post("/password-reset/confirm", response={200: MessageOut, 400: ErrorOut}, auth=None)
def password_reset_confirm(request: HttpRequest, payload: PasswordResetConfirmIn):
    try:
        AuthService.reset_password(payload.token, payload.new_password)
        return 200, MessageOut(message="Password reset successfully.")
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


# --- Authenticated (use router-level JWTAuth) ---

@router.post("/logout", response={200: MessageOut, 400: ErrorOut})
def logout(request: HttpRequest, payload: LogoutIn):
    try:
        AuthService.logout(payload.refresh)
        return 200, MessageOut(message="Successfully logged out.")
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


@router.post("/change-password", response={200: MessageOut, 400: ErrorOut})
def change_password(request: HttpRequest, payload: ChangePasswordIn):
    try:
        AuthService.change_password(request.user, payload.old_password, payload.new_password)
        return 200, MessageOut(message="Password changed successfully.")
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


@router.get("/me", response={200: UserOut})
def me(request: HttpRequest):
    return 200, request.user


# --- Admin only ---

@router.post("/admin/lock/{user_id}", response={200: MessageOut, 404: ErrorOut})
def admin_lock_user(request: HttpRequest, user_id: str):
    from .models import User
    if request.user.role != UserRole.ADMIN:
        return 403, ErrorOut(detail="Admin only.")
    try:
        AuthService.lock_user(User.objects.get(pk=user_id))
        return 200, MessageOut(message="User locked.")
    except User.DoesNotExist:
        return 404, ErrorOut(detail="User not found.")


@router.post("/admin/unlock/{user_id}", response={200: MessageOut, 404: ErrorOut})
def admin_unlock_user(request: HttpRequest, user_id: str):
    from .models import User
    if request.user.role != UserRole.ADMIN:
        return 403, ErrorOut(detail="Admin only.")
    try:
        AuthService.unlock_user(User.objects.get(pk=user_id))
        return 200, MessageOut(message="User unlocked.")
    except User.DoesNotExist:
        return 404, ErrorOut(detail="User not found.")


@router.post("/admin/deactivate/{user_id}", response={200: MessageOut, 404: ErrorOut})
def admin_deactivate_user(request: HttpRequest, user_id: str):
    from .models import User
    if request.user.role != UserRole.ADMIN:
        return 403, ErrorOut(detail="Admin only.")
    try:
        AuthService.deactivate_user(User.objects.get(pk=user_id))
        return 200, MessageOut(message="User deactivated.")
    except User.DoesNotExist:
        return 404, ErrorOut(detail="User not found.")


@router.post("/admin/activate/{user_id}", response={200: MessageOut, 404: ErrorOut})
def admin_activate_user(request: HttpRequest, user_id: str):
    from .models import User
    if request.user.role != UserRole.ADMIN:
        return 403, ErrorOut(detail="Admin only.")
    try:
        AuthService.activate_user(User.objects.get(pk=user_id))
        return 200, MessageOut(message="User activated.")
    except User.DoesNotExist:
        return 404, ErrorOut(detail="User not found.")