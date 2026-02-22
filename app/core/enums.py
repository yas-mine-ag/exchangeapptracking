from django.db import models
from django.utils.translation import gettext_lazy as _

class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', _('Admin')
    TRANSITAIRE = 'TRANSITAIRE', _('Transitaire')
    PORT_AGENT = 'PORT_AGENT', _('Port Agent')
    IMPORTATEUR = 'IMPORTATEUR', _('Importateur')

class ShipStatus(models.TextChoices):
    PENDING = 'PENDING', _('En attente')
    DOCKED = 'DOCKED', _('À quai')
    DEPARTED = 'DEPARTED', _('Parti')