from django.db import models
from django.utils.translation import gettext_lazy as _


class UserRole(models.TextChoices):
    TRANSITAIRE = 'TRANSITAIRE', _('Transitaire')
    DRIVER = 'DRIVER', _('Chauffeur')
    PORT_AGENT = 'PORT_AGENT', _('Agent portuaire')
    ADMIN = 'ADMIN', _('Administrateur')


class JobStatus(models.TextChoices):
    DRAFT = 'DRAFT', _('Brouillon')
    PUBLISHED = 'PUBLISHED', _('Publié')
    IN_PROGRESS = 'IN_PROGRESS', _('En cours')
    COMPLETED = 'COMPLETED', _('Terminé')
    CANCELLED = 'CANCELLED', _('Annulé')


class UnitStatus(models.TextChoices):
    PENDING = 'PENDING', _('En attente')
    ASSIGNED = 'ASSIGNED', _('Assigné')
    IN_PROGRESS = 'IN_PROGRESS', _('En cours')
    COMPLETED = 'COMPLETED', _('Terminé')
    CANCELLED = 'CANCELLED', _('Annulé')


class DriverStatus(models.TextChoices):
    AVAILABLE = 'AVAILABLE', _('Disponible')
    BUSY = 'BUSY', _('Occupé')
    SUSPENDED = 'SUSPENDED', _('Suspendu')


class TruckStatus(models.TextChoices):
    AVAILABLE = 'AVAILABLE', _('Disponible')
    IN_REPAIR = 'IN_REPAIR', _('En réparation')


class EntityStatus(models.TextChoices):
    ACTIVE = 'ACTIVE', _('Actif')
    SUSPENDED = 'SUSPENDED', _('Suspendu')
    PENDING = 'PENDING', _('en attente')