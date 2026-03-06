from django.db import models

from core.models import BaseModel


class TimeSlot(BaseModel):
    """
    Créneau horaire réservable pour une TransportUnit.
    Lié à une TransportUnit via FK dans jobs.TransportUnit.
    """

    startTime = models.DateTimeField()
    endTime = models.DateTimeField()
    isAvailable = models.BooleanField(default=True)

    def __str__(self):
        return f"Slot {self.startTime} → {self.endTime} ({'dispo' if self.isAvailable else 'réservé'})"


class Gate(BaseModel):
    """
    Portail d'entrée du terminal portuaire.
    Assigné par un Port Agent à une TransportUnit.
    """

    gateNumber = models.CharField(max_length=50)
    terminalId = models.CharField(max_length=100)
    isActive = models.BooleanField(default=True)

    portAgentId = models.ForeignKey(
        'port_agent.PortAgent',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_gates',
    )

    def __str__(self):
        return f"Gate {self.gateNumber} — Terminal {self.terminalId}"