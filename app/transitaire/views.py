from typing import List

from django.shortcuts import get_object_or_404
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Transitaire
from .schemas import (
    PartnerLinkSummarySchema,
    TransitaireCreateSchema,
    TransitaireOutSchema,
    TransitaireUpdateSchema,
)
from .services import TransitaireService

# Enregistré dans core/urls.py :
#   from transitaire.views import transitaire_router
#   api.add_router("/transitaires/", transitaire_router, auth=JWTAuth())
transitaire_router = Router(tags=["Transitaires"])


@transitaire_router.post(
    "/",
    response={201: TransitaireOutSchema, 409: dict},
    summary="Créer son profil Transitaire",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def create_profile(request, payload: TransitaireCreateSchema):
    try:
        transitaire = TransitaireService.createProfile(request.user, payload.dict())
    except Exception as exc:
        return 409, {"detail": str(exc)}

    return 201, transitaire


@transitaire_router.get(
    "/me/",
    response={200: TransitaireOutSchema, 404: dict},
    summary="Voir son propre profil",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE)
def get_my_profile(request):
    try:
        transitaire = TransitaireService.getProfile(request.user)
    except Transitaire.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    return 200, transitaire


@transitaire_router.put(
    "/me/",
    response={200: TransitaireOutSchema, 400: dict, 404: dict},
    summary="Modifier son propre profil",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE)
def update_my_profile(request, payload: TransitaireUpdateSchema):
    try:
        transitaire = TransitaireService.getProfile(request.user)
    except Transitaire.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    try:
        transitaire = TransitaireService.updateProfile(
            transitaire, payload.dict(exclude_none=True)
        )
    except Exception as exc:
        return 400, {"detail": str(exc)}

    return 200, transitaire


@transitaire_router.get(
    "/me/partners/",
    response=List[PartnerLinkSummarySchema],
    summary="Lister mes Importateurs partenaires",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE)
def list_my_importateurs(request):
    try:
        transitaire = TransitaireService.getProfile(request.user)
    except Transitaire.DoesNotExist:
        return []

    return list(
        TransitaireService.listPartners(transitaire).values(
            "id", "importateurId", "contractReference", "isActive"
        )
    )


@transitaire_router.get(
    "/me/stats/",
    response={200: dict, 404: dict},
    summary="Dashboard stats du Transitaire",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE)
def get_dashboard_stats(request):
    try:
        transitaire = TransitaireService.getProfile(request.user)
    except Transitaire.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    partners_count = TransitaireService.listPartners(transitaire).count()

    return 200, {
        "partners_count": partners_count,
        "status": transitaire.status,
        "is_verified": transitaire.is_verified,
    }


@transitaire_router.post(
    "/{transitaire_id}/suspend/",
    response={200: TransitaireOutSchema, 400: dict},
    summary="Suspendre un Transitaire (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def suspend_transitaire(request, transitaire_id):
    transitaire = get_object_or_404(Transitaire, pk=transitaire_id)

    try:
        transitaire = TransitaireService.suspendTransitaire(transitaire)
    except Exception as exc:
        return 400, {"detail": str(exc)}

    return 200, transitaire


@transitaire_router.post(
    "/{transitaire_id}/activate/",
    response={200: TransitaireOutSchema, 400: dict},
    summary="Activer un Transitaire (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def activate_transitaire(request, transitaire_id):
    transitaire = get_object_or_404(Transitaire, pk=transitaire_id)

    try:
        transitaire = TransitaireService.activateTransitaire(transitaire)
    except Exception as exc:
        return 400, {"detail": str(exc)}

    return 200, transitaire