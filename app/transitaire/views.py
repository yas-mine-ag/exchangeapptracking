import json
import jwt
from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone 
from django.views.decorators.csrf import csrf_exempt
from core.exceptions import ValidationError
from core.enums import TransitaireStatus
from .services import TransitaireService
from .models import Transitaire
from accounts.models import User


@csrf_exempt
def signup_transitaire(request):
   
    # Vérifier que la méthode est POST
    if request.method != 'POST':
        return JsonResponse(
            {"error": "Méthode non autorisée"}, 
            status=405
        )
    
    try:
        #requpere les donnees format json
        data = json.loads(request.body)  
        
        # creation
        result = TransitaireService.create_transitaire_account(data)  
        
        return JsonResponse(result, status=201) 

    except json.JSONDecodeError:
        # 1 Erreur de format JSON
        return JsonResponse({"error": "Format JSON invalide"}, status=400)
    
    except KeyError as e:
        # erreur Champ manquant
        return JsonResponse({"error": f"Champ manquant: {e}"}, status=400)
    
    except ValidationError as e:
        # erreur format donnees
        return JsonResponse({"error": str(e)}, status=400)
    
    except Exception as e:
        # 4⃣ Autres erreurs
        return JsonResponse({"error": f"Erreur serveur: {str(e)}"}, status=500)
    
    

def jwt_required(view_func):
    def wrapper(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({"error": "Token manquant"}, status=401)
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            request.user = User.objects.get(id=payload['user_id'])
            return view_func(request, *args, **kwargs)
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token expiré"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Token invalide"}, status=401)
        except User.DoesNotExist:
            return JsonResponse({"error": "Utilisateur non trouvé"}, status=401)
    return wrapper

@jwt_required
def get_profile(request):
    """Récupère le profil du transitaire connecté"""
    
    # Vérifier la méthode HTTP 
    if request.method != 'GET':
        return JsonResponse({"error": "Méthode non autorisée"}, status=405)
    
    try:
       # Récupérer le profil transitaire
        transitaire = request.user.transitaire_profile
        
        #  Vérifier le statut de validation
        if transitaire.status == TransitaireStatus.PENDING:
            return JsonResponse({
                "error": "Votre compte est en attente de validation par l'administrateur",
                "status": transitaire.status
            }, status=403)
        
        if transitaire.status == TransitaireStatus.REJECTED:
            return JsonResponse({
                "error": "Votre compte a été rejeté. Contactez l'administrateur.",
                "status": transitaire.status
            }, status=403)
        
        # Retourner le profil (uniquement ida actif)
        return JsonResponse({
            "username": request.user.username,
            "email": request.user.email,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "phone": request.user.phone,
            "fullName": transitaire.fullName,
            "registrationNumber": transitaire.registrationNumber,
            "address": transitaire.address,
            "status": transitaire.status
        })
        
    except Transitaire.DoesNotExist:
        return JsonResponse({"error": "Profil transitaire non trouvé"}, status=404)
    
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@jwt_required 
def soft_delete_account(request):
    if request.method != 'DELETE':  
        return JsonResponse({"error": "Méthode non autorisée"}, status=405)
    
    try:
        result = TransitaireService.soft_delete_user(request.user)
        return JsonResponse(result, status=200)
    except ValidationError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
       print(f"Erreur technique: {str(e)}")  
       return JsonResponse({
        "error": "Une erreur technique est survenue. Veuillez réessayer plus tard."
    }, status=500)


@csrf_exempt
@jwt_required
def update_profile(request):
    """Met à jour le profil du transitaire"""
    if request.method != 'PUT':
        return JsonResponse({"error": "Méthode non autorisée"}, status=405)
    
    try:
        data = json.loads(request.body)
        result = TransitaireService.update_profile(request.user, data)
        return JsonResponse(result, status=200)
        
    except ValidationError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Format JSON invalide"}, status=400)
    except Exception as e:
        print(f"Erreur technique: {str(e)}")
        return JsonResponse({
            "error": "Une erreur technique est survenue. Veuillez réessayer plus tard."
        }, status=500)    
    

@jwt_required
def get_pending_transitaires(request):
    """Liste les transitaires en attente de validation (admin only)"""
    if request.user.role != 'ADMIN':
        return JsonResponse({"error": "Accès non autorisé"}, status=403)
    
    pending = Transitaire.objects.filter(status='PENDING', is_verified=False)
    data = [{
        "id": str(t.id),
        "username": t.user.username,
        "fullName": t.fullName,
        "registrationNumber": t.registrationNumber,
        "address": t.address,
        "created_at": t.created_at
    } for t in pending]
    
    return JsonResponse({"pending": data})

@jwt_required
def verify_transitaire(request, transitaire_id):
    """Valide ou rejette un transitaire (admin only)"""
    if request.user.role != 'ADMIN':
        return JsonResponse({"error": "Accès non autorisé"}, status=403)
    
    try:
        transitaire = Transitaire.objects.get(id=transitaire_id)
        action = request.GET.get('action', 'approve')
        
        if action == 'approve':
            transitaire.status = 'ACTIVE'
            transitaire.is_verified = True
            transitaire.verified_at = timezone.now()
            transitaire.verified_by = request.user
            message = "Transitaire validé avec succès"
        elif action == 'reject':
            transitaire.status = 'REJECTED'
            message = "Transitaire rejeté"
        else:
            return JsonResponse({"error": "Action invalide"}, status=400)
        
        transitaire.save()
        return JsonResponse({"message": message})
        
    except Transitaire.DoesNotExist:
        return JsonResponse({"error": "Transitaire non trouvé"}, status=404)
