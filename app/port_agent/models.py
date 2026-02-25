from django.db import models

from core.enums import EntityStatus
from core.models import BaseModel


class PortAgent(BaseModel):
    """
    Profil d'un agent portuaire.
    1 User → 0..1 PortAgent (OneToOne via FK string — pas d'import direct de accounts).

    Responsabilités métier :
    - Gestion des Gates (app planning)
    - Validation QR Code à l'entrée du port (app access_control)
    """

    userId = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="port_agent_profile",
        help_text="Compte utilisateur lié à cet agent portuaire",
    )

    fullName = models.CharField(
        max_length=255,
        help_text="Nom complet de l'agent",
    )

    badgeNumber = models.CharField(
        max_length=100,
        unique=True,
        help_text="Numéro de badge unique de l'agent",
    )

    terminalId = models.CharField(
        max_length=100,
        help_text="Identifiant du terminal portuaire affecté",
    )

    contactPhone = models.CharField(
        max_length=30,
        help_text="Numéro de téléphone de l'agent",
    )

    status = models.CharField(
        max_length=20,
        choices=EntityStatus.choices,
        default=EntityStatus.ACTIVE,
        help_text="Statut du compte agent portuaire",
    )

    class Meta:
        verbose_name = "Port Agent"
        verbose_name_plural = "Port Agents"
        ordering = ["fullName"]

    def __str__(self) -> str:
        return f"{self.fullName} — Badge {self.badgeNumber} ({self.terminalId})"