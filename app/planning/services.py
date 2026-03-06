from django.core.exceptions import ValidationError

from core.signals import timeslot_reserved

from .models import Gate, TimeSlot


class PlanningService:

    # ------------------------------------------------------------------
    # Auto-planning (appelé à la création d'une TransportUnit)
    # ------------------------------------------------------------------

    @staticmethod
    def planUnit(transport_unit):
        """
        Point d'entrée principal — appelé par JobService.addTransportUnit().
        Assigne automatiquement un TimeSlot ET un Gate à la TransportUnit.
        Si aucun créneau ou gate dispo, lève une ValidationError.
        """
        PlanningService.autoScheduleUnit(transport_unit)
        PlanningService.autoAssignGate(transport_unit)

    @staticmethod
    def autoScheduleUnit(transport_unit):
        """Réserve le premier TimeSlot disponible pour une TransportUnit."""
        if transport_unit.timeSlotId_id is not None:
            return  # Déjà planifié

        time_slot = TimeSlot.objects.filter(isAvailable=True).order_by("startTime").first()

        if not time_slot:
            raise ValidationError(
                "Aucun créneau disponible. L'administrateur doit créer des créneaux "
                "via POST /api/planning/timeslots/"
            )

        time_slot.isAvailable = False
        time_slot.save(update_fields=["isAvailable", "updated_at"])

        transport_unit.timeSlotId = time_slot
        transport_unit.save(update_fields=["timeSlotId", "updated_at"])

        timeslot_reserved.send(
            sender=TimeSlot,
            instance=time_slot,
            user=None,
            metadata={"transport_unit_id": str(transport_unit.pk)},
        )

    @staticmethod
    def autoAssignGate(transport_unit):
        """Assigne le premier Gate actif disponible à la TransportUnit."""
        if transport_unit.gateId_id is not None:
            return  # Déjà assigné

        gate = Gate.objects.filter(isActive=True).first()

        if not gate:
            raise ValidationError(
                "Aucun gate actif disponible. L'administrateur doit créer des gates "
                "via POST /api/planning/gates/"
            )

        transport_unit.gateId = gate
        transport_unit.save(update_fields=["gateId", "updated_at"])

    # ------------------------------------------------------------------
    # TimeSlots
    # ------------------------------------------------------------------

    @staticmethod
    def createTimeSlot(start_time, end_time):
        """Crée un créneau. ADMIN seulement."""
        if end_time <= start_time:
            raise ValidationError("La date de fin doit être après la date de début.")

        return TimeSlot.objects.create(
            startTime=start_time,
            endTime=end_time,
            isAvailable=True,
        )

    @staticmethod
    def listAvailableTimeSlots():
        return TimeSlot.objects.filter(isAvailable=True).order_by("startTime")

    @staticmethod
    def releaseTimeSlot(time_slot):
        """Libère un créneau et détache la TransportUnit liée."""
        if time_slot.isAvailable:
            raise ValidationError("Ce créneau est déjà disponible.")

        from jobs.models import TransportUnit
        TransportUnit.objects.filter(timeSlotId=time_slot).update(timeSlotId=None)

        time_slot.isAvailable = True
        time_slot.save(update_fields=["isAvailable", "updated_at"])
        return time_slot

    # ------------------------------------------------------------------
    # Gates
    # ------------------------------------------------------------------

    @staticmethod
    def createGate(gate_number, terminal_id):
        """Crée un Gate. ADMIN seulement."""
        return Gate.objects.create(
            gateNumber=gate_number,
            terminalId=terminal_id,
            isActive=True,
        )

    @staticmethod
    def listGates():
        return Gate.objects.filter(isActive=True)