from base.models import BaseModel
from django.db import models

class ReservationRequest(BaseModel):
    offer = models.ForeignKey('offers.TransportOffer', on_delete=models.CASCADE) 
    buyer = models.ForeignKey('autho.User', on_delete=models.CASCADE) 
    status = models.CharField(max_length=20, default='PENDING') # PENDING, ACCEPTED, REFUSED 
    scheduling_date = models.DateTimeField(null=True) 