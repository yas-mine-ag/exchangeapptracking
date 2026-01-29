from base.models import BaseModel
from django.db import models


class ActivityLog(BaseModel):
    admin = models.ForeignKey("autho.User", on_delete=models.CASCADE)
    action_type = models.CharField(max_length=100)
    target_id = models.UUIDField()
