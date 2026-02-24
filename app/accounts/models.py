from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import BaseModel
from core.enums import UserRole

class User(AbstractUser, BaseModel):
   
    username = None
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        help_text="Rôle de l'utilisateur dans la plateforme"
    )


   
    is_email_verified = models.BooleanField(
        default=False,
        help_text="Email vérifié ?"
    )
    
    failed_login_attempts = models.IntegerField(
        default=0,
        help_text="Nombre de tentatives de connexion échouées"
    )
    
    is_locked = models.BooleanField(
        default=False,
        help_text="Compte bloqué après trop d'échecs ?"
    )


    phone = models.CharField(
        max_length=20,
        help_text="Numéro de téléphone (optionnel)"
    )

    USERNAME_FIELD = 'email' 
    REQUIRED_FIELDS = ['first_name', 'last_name', 'phone'] 


    
    class Meta:
        db_table = 'accounts_users'
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]


   
    
    def __str__(self):
        """Représentation textuelle"""
        return f"{self.email} ({self.role})"
    
    def get_full_name(self):
        """Retourne le nom complet (déjà dans AbstractUser)"""
        return super().get_full_name()
    
    def increment_failed_attempts(self):
        """Incrémente le compteur et bloque si nécessaire"""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.is_locked = True
        self.save(update_fields=['failed_login_attempts', 'is_locked'])
    
    def reset_failed_attempts(self):
        """Réinitialise le compteur après connexion réussie"""
        self.failed_login_attempts = 0
        self.save(update_fields=['failed_login_attempts'])
    
    def lock(self):
        """Bloque le compte manuellement"""
        self.is_locked = True
        self.save(update_fields=['is_locked'])
    
    def unlock(self):
        """Débloque le compte"""
        self.is_locked = False
        self.failed_login_attempts = 0
        self.save(update_fields=['is_locked', 'failed_login_attempts'])
