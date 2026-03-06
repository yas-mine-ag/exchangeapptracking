from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import PartnerLink
from .schemas import (MessageSchema,PartnerLinkCreateSchema,PartnerLinkDeactivateSchema,PartnerLinkOutSchema,)
from .services import PartnerService

partner_router = Router(tags=["Partners"])


@partner_router.post(
    "/link/",
    response={201: PartnerLinkOutSchema, 400: dict, 403: dict},
    summary="Créer un partenariat Transitaire ↔ Importateur",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def link_partners(request, payload: PartnerLinkCreateSchema):
    # Récupère les objets via leurs IDs — pas d'import direct des models cross-app
    # get_object_or_404 utilise les string refs Django, pas des imports de models
    from transitaire.models import Transitaire
    from importateurs.models import Importateur

    transitaire = get_object_or_404(Transitaire, pk=payload.transitaireId)
    importateur = get_object_or_404(Importateur, pk=payload.importateurId)

    # Ownership : un TRANSITAIRE ne peut lier que son propre profil
    if request.user.role == UserRole.TRANSITAIRE:
        if transitaire.user != request.user:
            return 403, {"detail": "Vous ne pouvez créer un partenariat que pour votre propre profil."}

    try:
        link = PartnerService.linkTransitaireImportateur(
            transitaire, importateur, payload.contractReference
        )
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 201, link


@partner_router.post(
    "/unlink/",
    response={200: MessageSchema, 400: dict, 403: dict},
    summary="Désactiver un partenariat Transitaire ↔ Importateur",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def unlink_partners(request, payload: PartnerLinkDeactivateSchema):
    from transitaire.models import Transitaire
    from importateurs.models import Importateur

    transitaire = get_object_or_404(Transitaire, pk=payload.transitaireId)
    importateur = get_object_or_404(Importateur, pk=payload.importateurId)

    if request.user.role == UserRole.TRANSITAIRE:
        if transitaire.user != request.user:
            return 403, {"detail": "Vous ne pouvez désactiver que vos propres partenariats."}

    try:
        PartnerService.unlinkPartner(transitaire, importateur)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, {"message": "Partenariat désactivé avec succès."}