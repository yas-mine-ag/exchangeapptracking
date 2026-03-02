from __future__ import annotations

from uuid import UUID

from django.core.exceptions import ValidationError

from core.signals import timeslot_reserved

from .models import Gate, TimeSlot


class PlanningService:

    @staticmethod
    def list_available_timeslots() -> list[TimeSlot]:
        return list(TimeSlot.objects.filter(isAvailable=True).order_by("startTime"))

    @staticmethod
    def reserve_timeslot(timeslot: TimeSlot, transport_unit_id: UUID, user) -> TimeSlot:
        if not timeslot.isAvailable:
            raise ValidationError("This timeslot is already reserved.")

        timeslot.isAvailable = False
        timeslot.transportUnitId = transport_unit_id
        timeslot.save(update_fields=["isAvailable", "transportUnitId"])

        timeslot_reserved.send(
            sender=TimeSlot,
            instance=timeslot,
            user=user,
            metadata={"transport_unit_id": str(transport_unit_id)},
        )

        return timeslot

    @staticmethod
    def release_timeslot(timeslot: TimeSlot) -> TimeSlot:
        timeslot.isAvailable = True
        timeslot.transportUnitId = None
        timeslot.save(update_fields=["isAvailable", "transportUnitId"])
        return timeslot

    @staticmethod
    def assign_gate(gate: Gate, transport_unit_id: UUID) -> Gate:
        if not gate.isActive:
            raise ValidationError("This gate is not active.")

        gate.transportUnitId = transport_unit_id
        gate.save(update_fields=["transportUnitId"])
        return gate

    @staticmethod
    def auto_schedule_unit(transport_unit_id: UUID, user) -> TimeSlot:
        """Find and reserve the first available timeslot for a transport unit."""
        timeslot = TimeSlot.objects.filter(isAvailable=True).order_by("startTime").first()

        if timeslot is None:
            raise ValidationError("No available timeslots found.")

        return PlanningService.reserve_timeslot(timeslot, transport_unit_id, user)