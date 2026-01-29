from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
class User(AbstractUser):
    ROLE_CHOICES = [
        ('vendeur', 'vendeur'),
        ('acheteur', 'acheteur'),
        ('admin', 'admin'),
        ('agent', 'agent'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    # Ajoutez ces deux champs pour résoudre les erreurs E304
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='autho_user_set',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='autho_user_permissions_set',
        blank=True
    )

class Wallet(models.Model):
    # Un wallet par utilisateur
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    # Solde avec 2 décimales
    solde = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    devise = models.CharField(max_length=3, default='DZD') 
    def __str__(self):
        return f"Wallet de {self.user.username} - {self.solde} {self.devise}"

# Signal pour créer le wallet automatiquement à la création de l'utilisateur
@receiver(post_save, sender=User)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        Wallet.objects.create(user=instance)    