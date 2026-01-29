from base.models import BaseModel
from django.db import models

class TransportOffer(BaseModel):
    container = models.ForeignKey('container.Container', on_delete=models.CASCADE) 
    origin = models.CharField(max_length=255)
    destination = models.CharField(max_length=255) 
    price = models.DecimalField(max_digits=10, decimal_places=2) 