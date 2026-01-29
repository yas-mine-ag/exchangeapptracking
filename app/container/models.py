from django.db import models
from base.models import BaseModel

class Container(BaseModel):
    # Liste simple avec uniquement les valeurs brutes demandées
    TYPE_CHOICES = [
        ('20', '20'),
        ('40', '40'),
        ('frigo', 'frigo'),
    ]
    
    owner = models.ForeignKey('autho.User', on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    capacity = models.FloatField() 
    is_available = models.BooleanField(default=True) 