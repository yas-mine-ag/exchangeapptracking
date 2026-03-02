from __future__ import annotations

from django.dispatch import receiver

from core.signals import unit_assigned_to_driver

from .services import PlanningService
from .models import TimeSlot


@receiver(unit_assigned_to_driver)
def on_unit_assigned_auto_schedule(sender, instance, user, metadata, **kwargs):
    """
    When a driver is assigned to a TransportUnit (emitted by jobs),
    automatically find and reserve a timeslot if none is already reserved.

    instance = TransportUnit (we only have its ID — no import from jobs)
    """
    transport_unit_id = instance.pk

    # Only auto-schedule if no timeslot already reserved for this unit
    already_scheduled = TimeSlot.objects.filter(
        transportUnitId=transport_unit_id,
        isAvailable=False,
    ).exists()

    if not already_scheduled:
        try:
            PlanningService.auto_schedule_unit(transport_unit_id, user)
        except Exception:
            # Log but don't crash the jobs flow
            import logging
            logging.getLogger(__name__).warning(
                "Auto-schedule failed for unit %s — no available timeslots.",
                transport_unit_id,
            )