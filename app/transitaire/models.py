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
    
    companyName = models.CharField(
        max_length=255,
        help_text="Nom de l'entreprise"
    )
    
    registrationNumber = models.CharField(
        max_length=100,
        help_text="Numéro d'enregistrement / RC"
    )

    address = models.TextField(help_text="Adresse de l'entreprise")
    
    # Statut (optionnel, si tu veux gérer des statuts)
    STATUS_CHOICES = [
        ('ACTIVE', 'Actif'),
        ('SUSPENDED', 'Suspendu'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ACTIVE',
        help_text="Statut du compte transitaire"
    )
    
    def __str__(self):
        return f"{self.companyName} - {self.user.email}"