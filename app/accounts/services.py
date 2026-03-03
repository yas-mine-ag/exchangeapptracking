from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone as dt_timezone

import jwt
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.utils import timezone

from core.enums import UserRole
from core.signals import user_locked, user_role_changed

from .models import User

logger = logging.getLogger(__name__)

_JWT_ALGORITHM = "HS256"
_ACCESS_TOKEN_EXP_MINUTES = 15
_REFRESH_TOKEN_EXP_DAYS = 7
_MAX_FAILED_ATTEMPTS = 5
_EMAIL_VERIFICATION_TTL_SECONDS = 86_400   # 24h
_PASSWORD_RESET_TTL_SECONDS = 3_600        # 1h


def _utc_now() -> datetime:
    return datetime.now(tz=dt_timezone.utc)


class AuthService:

    # --- Registration ---

    @staticmethod
    def register_user(username:str, email: str, password: str, role: UserRole) -> User:
        if not isinstance(role, UserRole):
            raise ValidationError(f"Invalid role: {role!r}.")

        if User.objects.filter(email=email).exists():
            raise ValidationError("An account with this email already exists.")

        user = User.objects.create_user(username=username, email=email, password=password, role=role)
        AuthService._dispatch_verification_email(user)
        return user

    # --- Authentication ---

    @staticmethod
    def authenticate(login: str, password: str) -> dict:
        try:
            user = User.objects.get(email=login)
        except User.DoesNotExist:
            try:
                user=User.objects.get(username = login)
            except User.DoesNotExist:
                raise ValidationError("Invalid credentials.")

        if user.isLocked:
            raise ValidationError("Account is locked. Contact an administrator.")

        # AbstractUser's is_active is the Django-standard deactivation flag
        if not user.is_active:
            raise ValidationError("Account is deactivated.")

        if not user.check_password(password):
            user.failedLoginAttempts += 1
            if user.failedLoginAttempts >= _MAX_FAILED_ATTEMPTS:
                user.lock_account()
                user_locked.send(sender=User, instance=user, user=user, metadata={})
            else:
                user.save(update_fields=["failedLoginAttempts"])
            raise ValidationError("Invalid credentials.")

        user.failedLoginAttempts = 0
        user.last_login = timezone.now()
        user.save(update_fields=["failedLoginAttempts", "last_login"])

        return {
            "access": AuthService._generate_access_token(user),
            "refresh": AuthService._generate_refresh_token(user),
            "user": user,
        }

    # --- Token management ---

    @staticmethod
    def refresh_access_token(refresh_token: str) -> str:
        try:
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=[_JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise ValidationError("Refresh token has expired.")
        except jwt.InvalidTokenError:
            raise ValidationError("Invalid token.")

        if payload.get("type") != "refresh":
            raise ValidationError("Token type mismatch: expected refresh token.")

        try:
            user = User.objects.get(pk=payload["user_id"])
        except User.DoesNotExist:
            raise ValidationError("User no longer exists.")

        return AuthService._generate_access_token(user)

    @staticmethod
    def logout(refresh_token: str) -> None:
        try:
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=[_JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise ValidationError("Token already expired.")
        except jwt.InvalidTokenError:
            raise ValidationError("Invalid token.")

        if payload.get("type") != "refresh":
            raise ValidationError("Not a refresh token.")

        # TODO: add token to Redis/DB blacklist
        logger.info("Logout stub called for user_id=%s", payload.get("user_id"))

    # --- Email verification ---

    @staticmethod
    def verify_email(token: str) -> User:
        signer = TimestampSigner()
        try:
            email = signer.unsign(token, max_age=_EMAIL_VERIFICATION_TTL_SECONDS)
        except SignatureExpired:
            raise ValidationError("Verification link has expired.")
        except BadSignature:
            raise ValidationError("Invalid verification token.")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise ValidationError("User not found.")

        if not user.isEmailVerified:
            user.isEmailVerified = True
            user.save(update_fields=["isEmailVerified"])

        return user

    @staticmethod
    def resend_verification_email(user: User) -> None:
        AuthService._dispatch_verification_email(user)

    # --- Password management ---

    @staticmethod
    def generate_password_reset_token(email: str) -> str:
        signer = TimestampSigner()
        return signer.sign(email)

    @staticmethod
    def reset_password(token: str, new_password: str) -> User:
        signer = TimestampSigner()
        try:
            email = signer.unsign(token, max_age=_PASSWORD_RESET_TTL_SECONDS)
        except SignatureExpired:
            raise ValidationError("Password reset link has expired.")
        except BadSignature:
            raise ValidationError("Invalid or tampered reset token.")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise ValidationError("User not found.")

        user.set_password(new_password)
        user.save(update_fields=["password"])
        return user

    @staticmethod
    def change_password(user: User, old_password: str, new_password: str) -> User:
        if not user.check_password(old_password):
            raise ValidationError("Current password is incorrect.")
        user.set_password(new_password)
        user.save(update_fields=["password"])
        return user

    # --- Account lifecycle ---

    @staticmethod
    def lock_user(user: User) -> None:
        user.lock_account()
        user_locked.send(sender=User, instance=user, user=user, metadata={"reason": "admin_manual"})

    @staticmethod
    def unlock_user(user: User) -> None:
        user.isLocked = False
        user.failedLoginAttempts = 0
        user.save(update_fields=["isLocked", "failedLoginAttempts"])

    @staticmethod
    def deactivate_user(user: User) -> None:
        # Use Django's built-in is_active field
        user.is_active = False
        user.save(update_fields=["is_active"])

    @staticmethod
    def activate_user(user: User) -> None:
        user.is_active = True
        user.save(update_fields=["is_active"])

    # --- Private helpers ---

    @staticmethod
    def _generate_access_token(user: User) -> str:
        now = _utc_now()
        payload = {
            "user_id": str(user.pk),
            "role": user.role,
            "type": "access",
            "iat": now.timestamp(),
            "exp": (now + timedelta(minutes=_ACCESS_TOKEN_EXP_MINUTES)).timestamp(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=_JWT_ALGORITHM)

    @staticmethod
    def _generate_refresh_token(user: User) -> str:
        now = _utc_now()
        payload = {
            "user_id": str(user.pk),
            "type": "refresh",
            "iat": now.timestamp(),
            "exp": (now + timedelta(days=_REFRESH_TOKEN_EXP_DAYS)).timestamp(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=_JWT_ALGORITHM)
#for notifs later
    @staticmethod
    def _dispatch_verification_email(user: User) -> None:
        signer = TimestampSigner()
        token = signer.sign(user.email)
       
        logger.info("[EMAIL STUB] Verification token for %s: %s", user.email, token)