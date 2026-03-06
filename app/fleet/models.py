from django.db import models
from core.enums import TruckStatus
from core.models import BaseModel


class Truck(BaseModel):
    plateNumber = models.CharField(max_length=50, unique=True)
    containerTypeSupported = models.CharField(max_length=100)
    capacity = models.FloatField()
    status = models.CharField(
        max_length=20,
        choices=TruckStatus.choices,
        default=TruckStatus.AVAILABLE,
    )
    ownerDriverId = models.ForeignKey(
    'driver.Driver',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='owned_trucks',
    )

    class Meta:
        verbose_name = 'Truck'
        verbose_name_plural = 'Trucks'
        ordering = ['plateNumber']

    def __str__(self):
        return f'{self.plateNumber} ({self.containerTypeSupported} — {self.capacity}t)'
