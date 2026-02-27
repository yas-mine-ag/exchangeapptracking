from django.db import models

from core.enums import DriverStatus
from core.models import BaseModel


class Driver(BaseModel):
    """
    Profil chauffeur indépendant.
    1 User → 0..1 Driver (OneToOne via FK string vers accounts).
    Les Trucks associés sont accessibles via la reverse M2M 'trucks'
    définie dans fleet.Truck.
    """

    userId = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="driver_profile",
        help_text="Compte utilisateur lié à ce chauffeur",
    )

    fullName = models.CharField(
        max_length=255,
        help_text="Nom complet du chauffeur",
    )

    licenseNumber = models.CharField(
        max_length=100,
        unique=True,
        help_text="Numéro de permis de conduire",
    )

    phone = models.CharField(
        max_length=30,
        help_text="Numéro de téléphone",
    )

    status = models.CharField(
        max_length=20,
        choices=DriverStatus.choices,
        default=DriverStatus.AVAILABLE,
        help_text="Disponibilité du chauffeur",
    )

    class Meta:
        verbose_name = "Driver"
        verbose_name_plural = "Drivers"
        ordering = ["fullName"]

    def __str__(self) -> str:
        return f"{self.fullName} — {self.licenseNumber}"