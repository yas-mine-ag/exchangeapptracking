from django.db import models

from core.enums import EntityStatus
from core.models import BaseModel


class Importateur(BaseModel):
  

    name = models.CharField(
        max_length=255,
        help_text="Raison sociale de l'entreprise importatrice",
    )

    impoId = models.CharField(
        max_length=100,
        unique=True,
        help_text="Numéro d'identification fiscale (NIF/TVA)",
    )

    address = models.TextField(
        help_text="Adresse complète de l'entreprise",
    )

    contactPhone = models.CharField(
        max_length=30,
        help_text="Numéro de téléphone du contact principal",
    )

    status = models.CharField(
        max_length=20,
        choices=EntityStatus.choices,
        default=EntityStatus.ACTIVE,
        help_text="Statut du compte importateur",
    )

    class Meta:
        verbose_name = "Importateur"
        verbose_name_plural = "Importateurs"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.impoId})"