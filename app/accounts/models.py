from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import BaseModel
from core.enums import UserRole

class User(AbstractUser, BaseModel):
    """
    Custom User for Maritime BDA.
    Inherits UUID and Timestamps from Core.BaseModel.
    """
    role = models.CharField(
        max_length=20, 
        choices=UserRole.choices, 
        default=UserRole.ADMIN
    )
    is_verified = models.BooleanField(default=False)
    # Extra fields for the maritime context
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        db_table = 'accounts_users'

    def __str__(self):
        return f"{self.username} ({self.role})"