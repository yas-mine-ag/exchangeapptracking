from uuid import UUID
from ninja import Schema
from pydantic import EmailStr, field_validator, model_validator
from core.enums import UserRole


# --- Inbound ---

class RegisterIn(Schema):
    username : str
    email: EmailStr
    password: str
    role: UserRole

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v


class LoginIn(Schema):
    login: str
    password: str


class VerifyEmailIn(Schema):
    token: str


class RefreshTokenIn(Schema):
    refresh: str


class LogoutIn(Schema):
    refresh: str


class ChangePasswordIn(Schema):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v

    @model_validator(mode="after")
    def passwords_differ(self) -> "ChangePasswordIn":
        if self.old_password == self.new_password:
            raise ValueError("New password must differ from the current one.")
        return self


class PasswordResetRequestIn(Schema):
    email: EmailStr


class PasswordResetConfirmIn(Schema):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v


# --- Outbound ---

class UserOut(Schema):
    id: UUID
    username: str 
    email: EmailStr
    role: UserRole
    is_active: bool
    isEmailVerified: bool
    isLocked: bool


class TokenPairOut(Schema):
    access: str
    refresh: str
    user: UserOut


class AccessTokenOut(Schema):
    access: str


class MessageOut(Schema):
    message: str


class ErrorOut(Schema):
    detail: str