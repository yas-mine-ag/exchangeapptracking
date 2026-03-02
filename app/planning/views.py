from __future__ import annotations

from uuid import UUID

from django.core.exceptions import ValidationError
from django.http import HttpRequest
from ninja import Router

from accounts.auth import JWTAuth
from core.enums import UserRole

from .models import Gate, TimeSlot
from .schemas import AssignGateIn, ErrorOut, GateOut, MessageOut, ReserveTimeSlotIn, TimeSlotOut
from .services import PlanningService

router = Router(tags=["Planning"], auth=JWTAuth())


def _err(exc: ValidationError) -> str:
    if hasattr(exc, "messages"):
        return " ".join(exc.messages)
    return str(exc)


# --- All authenticated users ---

@router.get("/timeslots", response={200: list[TimeSlotOut]})
def list_available_timeslots(request: HttpRequest):
    return 200, PlanningService.list_available_timeslots()


# --- TRANSITAIRE or ADMIN ---

@router.post("/timeslots/{timeslot_id}/reserve", response={200: TimeSlotOut, 400: ErrorOut, 403: ErrorOut, 404: ErrorOut})
def reserve_timeslot(request: HttpRequest, timeslot_id: UUID, payload: ReserveTimeSlotIn):
    if request.user.role not in (UserRole.TRANSITAIRE, UserRole.ADMIN):
        return 403, ErrorOut(detail="Only TRANSITAIRE or ADMIN can reserve timeslots.")

    try:
        timeslot = TimeSlot.objects.get(pk=timeslot_id)
    except TimeSlot.DoesNotExist:
        return 404, ErrorOut(detail="Timeslot not found.")

    try:
        return 200, PlanningService.reserve_timeslot(timeslot, payload.transport_unit_id, request.user)
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


@router.post("/timeslots/auto-schedule", response={200: TimeSlotOut, 400: ErrorOut, 403: ErrorOut})
def auto_schedule_unit(request: HttpRequest, payload: ReserveTimeSlotIn):
    if request.user.role not in (UserRole.TRANSITAIRE, UserRole.ADMIN):
        return 403, ErrorOut(detail="Only TRANSITAIRE or ADMIN can auto-schedule.")

    try:
        return 200, PlanningService.auto_schedule_unit(payload.transport_unit_id, request.user)
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))


# --- TRANSITAIRE, PORT_AGENT, or ADMIN ---

@router.post("/timeslots/{timeslot_id}/release", response={200: TimeSlotOut, 403: ErrorOut, 404: ErrorOut})
def release_timeslot(request: HttpRequest, timeslot_id: UUID):
    if request.user.role not in (UserRole.TRANSITAIRE, UserRole.PORT_AGENT, UserRole.ADMIN):
        return 403, ErrorOut(detail="Not authorized to release timeslots.")

    try:
        timeslot = TimeSlot.objects.get(pk=timeslot_id)
    except TimeSlot.DoesNotExist:
        return 404, ErrorOut(detail="Timeslot not found.")

    return 200, PlanningService.release_timeslot(timeslot)


# --- PORT_AGENT or ADMIN ---

@router.post("/gates/{gate_id}/assign", response={200: GateOut, 400: ErrorOut, 403: ErrorOut, 404: ErrorOut})
def assign_gate(request: HttpRequest, gate_id: UUID, payload: AssignGateIn):
    if request.user.role not in (UserRole.PORT_AGENT, UserRole.ADMIN):
        return 403, ErrorOut(detail="Only PORT_AGENT or ADMIN can assign gates.")

    try:
        gate = Gate.objects.get(pk=gate_id)
    except Gate.DoesNotExist:
        return 404, ErrorOut(detail="Gate not found.")

    try:
        return 200, PlanningService.assign_gate(gate, payload.transport_unit_id)
    except ValidationError as exc:
        return 400, ErrorOut(detail=_err(exc))