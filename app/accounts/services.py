import bcrypt
from django.core.mail import send_mail
from django.conf import settings
from core.exceptions import ValidationError
from .models import User

class AuthService:
    
    @staticmethod
    def hash_password(password):
        """Hash le mot de passe avec bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed):
        """Vérifie le mot de passe"""
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            hashed.encode('utf-8')
        )
    
    @staticmethod
    def registerUser(email, password, role, first_name, last_name, phone):
        """Crée un nouvel utilisateur"""
        
        # Validation de TOUS les champs obligatoires
        if not email:
            raise ValidationError("L'email est requis")
        if not password:
            raise ValidationError("Le mot de passe est requis")
        if not role:
            raise ValidationError("Le rôle est requis")
        if not first_name:
            raise ValidationError("Le prénom est requis")
        if not last_name:
            raise ValidationError("Le nom est requis")
        if not phone:
            raise ValidationError("Le téléphone est requis")
        
        # Vérifier unicité
        if User.objects.filter(email=email).exists():
            raise ValidationError("Email déjà utilisé")
        
        # Créer l'utilisateur
        user = User.objects.create_user(
            email=email,
            password=password,  
            role=role,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_email_verified=False,
            failed_login_attempts=0,
            is_locked=False
        )
        
        return user

    @staticmethod
    def authenticate(email, password):
        """Authentifie un utilisateur"""
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None
        
        # Vérifier si compte bloqué
        if user.is_locked:
            raise ValidationError("Compte bloqué. Contactez l'administrateur.")
        
        # Vérifier mot de passe
        if user.check_password(password):
            # Succès : reset compteur
            user.reset_failed_attempts()
            return user
        else:
            # Échec : incrémenter compteur
            user.increment_failed_attempts()
            return None