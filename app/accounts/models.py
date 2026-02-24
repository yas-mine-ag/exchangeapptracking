from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from core.models import BaseModel
from core.enums import UserRole


class User(BaseModel):

    email = models.EmailField(unique=True)
    passwordHash = models.CharField(max_length=255)

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        db_index=True
    )

    isActive = models.BooleanField(default=True)
    isEmailVerified = models.BooleanField(default=False)

    failedLoginAttempts = models.IntegerField(default=0)
    isLocked = models.BooleanField(default=False)

    lastLogin = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "accounts_users"
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["email"]),
        ]

    # -------- Password helpers -------- #

    def set_password(self, raw_password: str):
        self.passwordHash = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.passwordHash)

    def __str__(self):
        return f"{self.email} ({self.role})"