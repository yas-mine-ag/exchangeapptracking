from django.db import models

from core.models import BaseModel


class PartnerLink(BaseModel):
 
    transitaireId = models.ForeignKey(
        'transitaire.Transitaire',
        on_delete=models.CASCADE,
        related_name='transitaire_links',
    )

    importateurId = models.ForeignKey(
        'importateurs.Importateur',
        on_delete=models.CASCADE,
        related_name='importateur_links',
    )

    contractReference = models.CharField(max_length=255, null=True, blank=True)
    isActive = models.BooleanField(default=True)

    class Meta:
        unique_together = ('transitaireId', 'importateurId')

    def __str__(self):
        return f"{self.transitaireId} ↔ {self.importateurId} ({'actif' if self.isActive else 'inactif'})"