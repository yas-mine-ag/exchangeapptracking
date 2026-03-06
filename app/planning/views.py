import uuid
from typing import List

from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Gate, TimeSlot
from .schemas import (
    GateCreateSchema,
    GateOutSchema,
    TimeSlotCreateSchema,
    TimeSlotOutSchema,
    TimeSlotReleaseSchema,
)
from .services import PlanningService

# Enregistré dans core/urls.py :
#   from planning.views import planning_router
#   api.add_router("/planning/", planning_router, auth=JWTAuth())
planning_router = Router(tags=["Planning"])


# ---------------------------------------------------------------------------
# TimeSlots
# ---------------------------------------------------------------------------


@planning_router.post(
    "/timeslots/",
    response={201: TimeSlotOutSchema, 400: dict},
    summary="Créer un créneau (ADMIN) — définit la capacité du port",
)
@require_active_account
@require_role(UserRole.ADMIN)
def create_timeslot(request, payload: TimeSlotCreateSchema):
    """
    L'ADMIN crée les créneaux selon la capacité du port.
    Ex: créer 10 créneaux entre 8h et 10h = max 10 camions sur ce créneau.
    Le planning les attribue automatiquement à la création des TransportUnits.
    """
    try:
        slot = PlanningService.createTimeSlot(payload.startTime, payload.endTime)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 201, slot


@planning_router.get(
    "/timeslots/",
    response=List[TimeSlotOutSchema],
    summary="Lister les créneaux disponibles",
)
@require_active_account
def list_available_timeslots(request):
    return list(PlanningService.listAvailableTimeSlots())


@planning_router.post(
    "/timeslots/release/",
    response={200: TimeSlotOutSchema, 400: dict},
    summary="Libérer un créneau (ADMIN) — en cas d'annulation manuelle",
)
@require_active_account
@require_role(UserRole.ADMIN)
def release_timeslot(request, payload: TimeSlotReleaseSchema):
    time_slot = get_object_or_404(TimeSlot, pk=payload.timeSlotId)

    try:
        time_slot = PlanningService.releaseTimeSlot(time_slot)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, time_slot


# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------


@planning_router.post(
    "/gates/",
    response={201: GateOutSchema},
    summary="Créer un Gate (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def create_gate(request, payload: GateCreateSchema):
    gate = PlanningService.createGate(payload.gateNumber, payload.terminalId)
    return 201, gate


@planning_router.get(
    "/gates/",
    response=List[GateOutSchema],
    summary="Lister les Gates actifs",
)
@require_active_account
def list_gates(request):
    return list(PlanningService.listGates())