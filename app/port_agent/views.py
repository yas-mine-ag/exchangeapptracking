from typing import List

from django.shortcuts import get_object_or_404
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_own_resource, require_role

from .models import PortAgent
from .schemas import (
    GateSummarySchema,
    PortAgentCreateSchema,
    PortAgentOutSchema,
    PortAgentUpdateSchema,
)
from .services import PortAgentService

port_agent_router = Router(tags=["Port Agents"])


# ---------------------------------------------------------------------------
# Création de profil
# ---------------------------------------------------------------------------


@port_agent_router.post(
    "/",
    response={201: PortAgentOutSchema, 409: dict},
    summary="Créer un profil PortAgent",
)
@require_active_account
@require_role(UserRole.PORT_AGENT, UserRole.ADMIN)
def create_profile(request, payload: PortAgentCreateSchema):
   
    try:
        port_agent = PortAgentService.createProfile(request.user, **payload.dict())
    except ValueError as exc:
        return 409, {"detail": str(exc)}

    return 201, port_agent



@port_agent_router.get(
    "/me/",
    response={200: PortAgentOutSchema, 404: dict},
    summary="Voir son propre profil (PORT_AGENT)",
)
@require_active_account
@require_role(UserRole.PORT_AGENT)
def get_my_profile(request):
    try:
        port_agent = PortAgentService.getProfile(request.user)
    except PortAgent.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    return 200, port_agent


@port_agent_router.put(
    "/me/",
    response={200: PortAgentOutSchema, 400: dict, 404: dict},
    summary="Modifier son propre profil (PORT_AGENT)",
)
@require_active_account
@require_role(UserRole.PORT_AGENT)
def update_my_profile(request, payload: PortAgentUpdateSchema):
 
    try:
        port_agent = PortAgentService.getProfile(request.user)
    except PortAgent.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    try:
        port_agent = PortAgentService.updateProfile(
            port_agent, **payload.dict(exclude_none=True)
        )
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, port_agent


# ---------------------------------------------------------------------------
# Gates assignés
# ---------------------------------------------------------------------------


@port_agent_router.get(
    "/me/gates/",
    response=List[GateSummarySchema],
    summary="Lister les Gates du terminal de l'agent connecté",
)
@require_active_account
@require_role(UserRole.PORT_AGENT)
def list_my_gates(request):
    try:
        port_agent = PortAgentService.getProfile(request.user)
    except PortAgent.DoesNotExist:
        return []

    return list(
        PortAgentService.listAssignedGates(port_agent).values(
            "id", "gateNumber", "terminalId", "isActive"
        )
    )


# ---------------------------------------------------------------------------
# Administration (ADMIN uniquement)
# ---------------------------------------------------------------------------


@port_agent_router.get(
    "/{port_agent_id}/",
    response={200: PortAgentOutSchema, 404: dict},
    summary="Voir le profil d'un PortAgent (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def get_port_agent(request, port_agent_id):
    port_agent = get_object_or_404(PortAgent, pk=port_agent_id)
    return 200, port_agent


@port_agent_router.post(
    "/{port_agent_id}/suspend/",
    response={200: PortAgentOutSchema, 400: dict},
    summary="Suspendre un PortAgent (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def suspend_port_agent(request, port_agent_id):
    port_agent = get_object_or_404(PortAgent, pk=port_agent_id)

    try:
        port_agent = PortAgentService.suspendPortAgent(port_agent)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, port_agent


@port_agent_router.post(
    "/{port_agent_id}/activate/",
    response={200: PortAgentOutSchema, 400: dict},
    summary="Activer un PortAgent (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def activate_port_agent(request, port_agent_id):
    port_agent = get_object_or_404(PortAgent, pk=port_agent_id)

    try:
        port_agent = PortAgentService.activatePortAgent(port_agent)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, port_agent