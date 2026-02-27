import uuid
from typing import List

from django.shortcuts import get_object_or_404
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Importateur
from .schemas import (
    ImportateurCreateSchema,
    ImportateurOutSchema,
    ImportateurUpdateSchema,
    PartnerLinkSummarySchema,
)
from .services import ImportateurService

importateur_router = Router(tags=["Importateurs"])


@importateur_router.post(
    "/",
    response={201: ImportateurOutSchema, 409: dict},
    summary="Créer un Importateur",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def create_importateur(request, payload: ImportateurCreateSchema):
    try:
        importateur = ImportateurService.createImportateur(**payload.dict())
    except ValueError as exc:
        return 409, {"detail": str(exc)}

    return 201, importateur


@importateur_router.get(
    "/{importateur_id}/",
    response=ImportateurOutSchema,
    summary="Détail d'un Importateur (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def get_importateur(request, importateur_id: uuid.UUID):
    return get_object_or_404(Importateur, pk=importateur_id)


@importateur_router.put(
    "/{importateur_id}/",
    response={200: ImportateurOutSchema, 400: dict, 403: dict},
    summary="Modifier un Importateur (TRANSITAIRE own | ADMIN)",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def update_importateur(request, importateur_id: uuid.UUID, payload: ImportateurUpdateSchema):
    importateur = get_object_or_404(Importateur, pk=importateur_id)

    
    if request.user.role != UserRole.ADMIN:
        has_link = importateur.importateur_links.filter(
            transitaireId=request.user.transitaire_profile.pk,
            isActive=True,
        ).exists()
        if not has_link:
            return 403, {"detail": "Vous n'êtes pas autorisé à modifier cet importateur."}

    try:
        importateur = ImportateurService.updateImportateur(
            importateur, **payload.dict(exclude_none=True)
        )
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, importateur


@importateur_router.post(
    "/{importateur_id}/suspend/",
    response={200: ImportateurOutSchema, 400: dict},
    summary="Suspendre un Importateur (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def suspend_importateur(request, importateur_id: uuid.UUID):
    importateur = get_object_or_404(Importateur, pk=importateur_id)

    try:
        importateur = ImportateurService.suspendImportateur(importateur)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, importateur


@importateur_router.post(
    "/{importateur_id}/activate/",
    response={200: ImportateurOutSchema, 400: dict},
    summary="Activer un Importateur (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def activate_importateur(request, importateur_id: uuid.UUID):
    importateur = get_object_or_404(Importateur, pk=importateur_id)

    try:
        importateur = ImportateurService.activateImportateur(importateur)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, importateur


# ---------------------------------------------------------------------------
# Lecture des partenaires
# ---------------------------------------------------------------------------


@importateur_router.get(
    "/{importateur_id}/transitaires/",
    response=List[PartnerLinkSummarySchema],
    summary="Lister les Transitaires partenaires d'un Importateur",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def list_transitaires(request, importateur_id: uuid.UUID):
    importateur = get_object_or_404(Importateur, pk=importateur_id)
    return list(ImportateurService.listTransitaires(importateur).values(
        "id", "transitaireId", "contractReference", "isActive"
    ))