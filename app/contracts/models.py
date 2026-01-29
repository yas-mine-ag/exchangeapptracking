from base.models import BaseModel
from django.db import models

class Contract(BaseModel):
    reservation = models.OneToOneField('demands.ReservationRequest', on_delete=models.CASCADE) 
    is_signed_seller = models.BooleanField(default=False)
    is_signed_buyer = models.BooleanField(default=False) 
    terms_content = models.TextField()