from core.enums import EntityStatus
from django.db import models
from core.models import BaseModel

class Transitaire(BaseModel):
   
    # Relation vers User 
    user = models.OneToOneField(
        'accounts.User',  
        on_delete=models.CASCADE,
        related_name='transitaire_profile'
    )
    
    # Informations professionnelles
    fullName = models.CharField(
        max_length=255,
        help_text="Nom complet du contact"
    )
    
    registrationNumber = models.CharField(
        max_length=100,
        unique = True,
        help_text="Numéro d'enregistrement / RC"
    )

    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)  
    verified_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='verified_transitaires')  

    address = models.TextField(help_text="Adresse de l'entreprise")
    
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Actif'),
        ('SUSPENDED', 'Suspendu'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=EntityStatus.choices,
        default=EntityStatus.PENDING,
        help_text="Statut du compte transitaire"
    )
    
    def __str__(self):
        return f"{self.companyName} - {self.user.email}"