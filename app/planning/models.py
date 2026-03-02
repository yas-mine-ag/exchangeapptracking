from django.db import models

from core.models import BaseModel


class TimeSlot(BaseModel):

    startTime = models.DateTimeField()
    endTime = models.DateTimeField()
    isAvailable = models.BooleanField(default=True)

    # No FK to jobs — planning is fully decoupled
    # transportUnitId is a plain UUID stored as a value, not a relation
    transportUnitId = models.UUIDField(null=True, blank=True)

    class Meta:
        db_table = "planning_timeslots"
        ordering = ["startTime"]

    def __str__(self) -> str:
        status = "available" if self.isAvailable else "reserved"
        return f"TimeSlot {self.startTime} → {self.endTime} [{status}]"


class Gate(BaseModel):

    gateNumber = models.CharField(max_length=20)
    terminalId = models.CharField(max_length=100)
    isActive = models.BooleanField(default=True)

    # Same — plain UUID, no FK
    transportUnitId = models.UUIDField(null=True, blank=True)

    class Meta:
        db_table = "planning_gates"
        unique_together = ("gateNumber", "terminalId")

    def __str__(self) -> str:
        return f"Gate {self.gateNumber} — Terminal {self.terminalId}"