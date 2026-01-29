from base.models import BaseModel
from django.db import models

class Transaction(BaseModel):
    MODES = [('ONLINE', 'Online'), ('IRL', 'In-Person')]
    contract = models.OneToOneField('contracts.Contract', on_delete=models.CASCADE) 
    amount = models.DecimalField(max_digits=10, decimal_places=2) 
    mode = models.CharField(max_length=10, choices=MODES) 
    is_confirmed = models.BooleanField(default=False) 