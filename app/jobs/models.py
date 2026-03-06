from django.db import models

from core.enums import JobStatus, UnitStatus
from core.models import BaseModel


class Job(BaseModel):
    """
    Agrégat root. Contient ses TransportUnits.
    Aucune autre app ne manipule les TransportUnits directement.

    Contrainte métier : (transitaireId, importateurId) doit correspondre
    à un PartnerLink actif — vérifié dans JobService.createJob().
    """

    transitaireId = models.ForeignKey(
        'transitaire.Transitaire',
        on_delete=models.PROTECT,
        related_name='jobs',
    )

    importateurId = models.ForeignKey(
        'importateurs.Importateur',
        on_delete=models.PROTECT,
        related_name='jobs',
    )

    deadline = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.DRAFT,
    )

    class Meta:
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
        ordering = ['-created_at']

    def __str__(self):
        return f"Job {self.pk} — {self.status}"


class TransportUnit(BaseModel):
    """
    Unité de transport appartenant à un Job.
    Toute manipulation passe par JobService ou TransportUnitService.
    """

    jobId = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='transport_units',
    )

    containerNumber = models.CharField(max_length=100)
    containerType = models.CharField(max_length=100)
    weight = models.FloatField()
    destination = models.CharField(max_length=255)

    # Assignations — toutes nullable car remplies progressivement
    driverId = models.ForeignKey(
        'driver.Driver',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transport_units',
    )

    truckId = models.ForeignKey(
        'fleet.Truck',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transport_units',
    )

    timeSlotId = models.ForeignKey(
        'planning.TimeSlot',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transport_units',
    )

    gateId = models.ForeignKey(
        'planning.Gate',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transport_units',
    )

    status = models.CharField(
        max_length=20,
        choices=UnitStatus.choices,
        default=UnitStatus.PENDING,
    )

    class Meta:
        verbose_name = 'Transport Unit'
        verbose_name_plural = 'Transport Units'
        ordering = ['created_at']

    def __str__(self):
        return f"Unit {self.containerNumber} — {self.status}"