from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from core.enums import UserRole
from core.models import BaseModel


class UserManager(BaseUserManager):

    def _create_user(self, email: str, password: str, **extra_fields) -> "User":
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields) -> "User":
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", UserRole.ADMIN)
        return self._create_user(email, password, **extra_fields)


class User(AbstractUser, BaseModel):
    """
    Custom User model for Maritime BDA.

    Inherits UUID pk, createdAt, updatedAt from BaseModel.
    Removes username; uses email as the unique identifier.
    AbstractUser handles password hashing, groups, permissions, is_staff — no boilerplate needed.
    """

    # Disable username — email is our identifier
    username = None

    email = models.EmailField(unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, db_index=True)

    isActive = models.BooleanField(default=True)
    isEmailVerified = models.BooleanField(default=False)
    failedLoginAttempts = models.IntegerField(default=0)
    isLocked = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["role"]

    class Meta:
        db_table = "accounts_users"
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["isLocked", "isActive"]),
        ]

    def __str__(self) -> str:
        return f"{self.email} [{self.role}]"

    # --- Domain helpers (signal emission stays in AuthService) ---

    def lock_account(self) -> None:
        self.isLocked = True
        self.failedLoginAttempts = 0
        self.save(update_fields=["isLocked", "failedLoginAttempts"])

    def reset_failed_attempts(self) -> None:
        self.failedLoginAttempts = 0
        self.save(update_fields=["failedLoginAttempts"])