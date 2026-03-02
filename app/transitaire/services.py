import re
from django.utils import timezone
from django.db import transaction
from accounts.services import AuthService
from accounts.models import User
from core.exceptions import ValidationError
from .models import Transitaire


class TransitaireService:
    
    @staticmethod
    def validate_transitaire_data(data):
        errors = {}
        
        
        if not data.get('registrationNumber'):
           errors['registrationNumber'] = "Le numéro d'enregistrement est requis"
        elif not re.match(r'^\d{2}[A-Z]\d+$', data['registrationNumber'].strip()):
          errors['registrationNumber'] = "Le numéro d'enregistrement doit être au format: 2 chiffres + 1 lettre + chiffres (ex: 20B1234567)"
      
        if not data.get('address'):
            errors['address'] = "L'adresse est requise"
        elif len(data['address'].strip()) < 4:
            errors['address'] = "L'adresse doit contenir au moins 4 caractères"
            
        return errors
    
    @staticmethod
    @transaction.atomic
    def create_transitaire_account(data):
        
        #Validation des données transitaire
        errors = TransitaireService.validate_transitaire_data(data)
        if errors:
            raise ValidationError(errors)
        
        #Création du User (via AuthService) : ytansitaire cree user, user detecte erreu et il l'envoie au transitaire e transitaire l'nvoi au views
        try:
            user = AuthService.registerUser(
                username=data['username'],
                phone=data['phone'],
                email=data['email'],
                password=data['password'],
                confirm_password=data['confirm_password'],
                role='TRANSITAIRE',
                first_name=data['first_name'],
                last_name=data['last_name']
            )
        except ValidationError as e:
            raise ValidationError(str(e))
        
        #maintenent la vraie sign up

        fullName = f"{data['first_name']} {data['last_name']}".strip() 
        transitaire = Transitaire.objects.create(
            user=user,
            fullName= fullName ,
            registrationNumber=data['registrationNumber'],
            address=data['address'],
            status='PENDING',  
            is_verified=False
            
        )
        
        return {
    'message': 'Compte créé avec succès. Votre compte est en attente de validation par un administrateur.',
    'user_id': user.id,
    'transitaire_id': transitaire.id,
    'phone': user.phone,
    'role': user.role, 
    'username': user.username,
    'status': transitaire.status  
}
    
    @staticmethod
    def soft_delete_user(user):
        """Logique métier de suppression"""
        if user.is_deleted:
            raise ValidationError("Compte déjà supprimé")
        
        user.is_deleted = True
        user.is_active = False
        user.deleted_at = timezone.now()
        user.save()
        
        return {"message":"Votre compte a été mis en sommeil. Vous pouvez le réactiver à tout moment dans les 30 prochains jours"}
        

    @staticmethod
    def update_profile(user, data):

     #modifier champs user
        user_updated = False
        errors = {}
        fullName_updated = False
        transitaire_updated = False
    
     # first_name
        if 'first_name' in data:
         if not data['first_name']:
            errors['first_name'] = "Le prénom ne peut pas être vide"
         elif len(data['first_name'].strip()) < 4:
            errors['first_name'] = "Le prénom doit contenir au moins 4 caractères"
         else:
            user.first_name = data['first_name']
            user_updated = True
            fullName_updated = True
    
     # last_name
        if 'last_name' in data:
         if not data['last_name']:
            errors['last_name'] = "Le nom ne peut pas être vide"
         elif len(data['last_name'].strip()) < 4:
            errors['last_name'] = "Le nom doit contenir au moins 4 caractères"
         else:
            user.last_name = data['last_name']
            user_updated = True
            fullName_updated = True
    
     # email
        if 'email' in data:
         if not data['email']:
            errors['email'] = "L'email ne peut pas être vide"
         elif '@' not in data['email']:
            errors['email'] = "L'email doit contenir un @"
         elif '.' not in data['email'].split('@')[-1]:
            errors['email'] = "L'email doit avoir un domaine valide"
         elif User.objects.filter(email=data['email']).exclude(id=user.id).exists():
            errors['email'] = "Cet email est déjà utilisé"
         else:
            user.email = data['email']
            user_updated = True
    
     # phone
        if 'phone' in data:
         if not data['phone']:
            errors['phone'] = "Le téléphone ne peut pas être vide"
         elif not data['phone'].isdigit() or len(data['phone']) != 10:
            errors['phone'] = "Le téléphone doit contenir exactement 10 chiffres"
         elif User.objects.filter(phone=data['phone']).exclude(id=user.id).exists():
            errors['phone'] = "Ce numéro est déjà utilisé"
         else:
            user.phone = data['phone']
            user_updated = True

         if 'password' in data and 'old_password' in data:
        # Vérifier l'ancien mot de passe
             if not user.check_password(data['old_password']):
                errors['old_password'] = "L'ancien mot de passe est incorrect"
             else:
           # Valider le nouveau mot de passe
                  new_password = data['password']
                  if len(new_password) < 8:
                      errors['password'] = "Le mot de passe doit contenir au moins 8 caractères"
                  elif not any(c.isupper() for c in new_password):
                     errors['password'] = "Le mot de passe doit contenir au moins une majuscule"
                  elif not any(c.islower() for c in new_password):
                     errors['password'] = "Le mot de passe doit contenir au moins une minuscule"
                  elif not any(c.isdigit() for c in new_password):
                     errors['password'] = "Le mot de passe doit contenir au moins un chiffre"
                  else:
                      user.set_password(new_password)
                      user_updated = True   

        
        transitaire = user.transitaire_profile
       
    
     # changer les infos de transitaire
    
     # fullName
        if fullName_updated:
         transitaire.fullName = f"{user.first_name} {user.last_name}"
    
    
     # registrationNumber
        if 'registrationNumber' in data:
         if not data['registrationNumber']:
            errors['registrationNumber'] = "Le numéro d'enregistrement ne peut pas être vide"
         elif not re.match(r'^\d{2}[A-Z]\d+$', data['registrationNumber'].strip()):
          errors['registrationNumber'] = "Le numéro d'enregistrement doit être au format: 2 chiffres + 1 lettre + chiffres (ex: 20B1234567)"
         else:
            transitaire.registrationNumber = data['registrationNumber']
            transitaire_updated = True
    
     # address
        if 'address' in data:
         if not data['address']:
            errors['address'] = "L'adresse ne peut pas être vide"
         elif len(data['address'].strip()) < 4:
            errors['address'] = "L'adresse doit contenir au moins 4 caractères"
         else:
            transitaire.address = data['address']
            transitaire_updated = True
        
    
     #  3. SI ERREURS ji mn validation 
        if errors:
         raise ValidationError(errors)
    
     #  sauvegarde 
        if transitaire_updated:
         transitaire.save()
        if user_updated:
         user.save()
    
        return {
            "message": "Profil mis à jour avec succès",
            "user": {
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone": user.phone
        },
            "transitaire": {
            "fullName": transitaire.fullName,
            "registrationNumber": transitaire.registrationNumber,
            "address": transitaire.address
        }
    }