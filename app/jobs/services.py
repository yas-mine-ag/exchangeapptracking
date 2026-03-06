from django.core.exceptions import ValidationError

from core.enums import JobStatus, UnitStatus, DriverStatus, TruckStatus
from core.signals import (
    job_created,
    job_published,
    job_cancelled,
    job_status_changed,
    unit_assigned_to_driver,
    unit_status_changed,
    unit_completed,
)

from .models import Job, TransportUnit


class JobService:

    @staticmethod
    def createJob(transitaire, importateur, deadline):
        """
        Crée un Job en statut DRAFT.
        Vérifie l'existence d'un PartnerLink actif avant création.
        """
        from partners.services import PartnerService

        if not PartnerService.validatePartner(transitaire, importateur):
            raise ValidationError(
                "Aucun partenariat actif entre ce transitaire et cet importateur."
            )

        job = Job.objects.create(
            transitaireId=transitaire,
            importateurId=importateur,
            deadline=deadline,
            status=JobStatus.DRAFT,
        )

        job_created.send(
            sender=Job,
            instance=job,
            user=transitaire.user,
            metadata={},
        )

        return job

    @staticmethod
    def updateDeadline(job, deadline):
        job.deadline = deadline
        job.save(update_fields=["deadline", "updated_at"])
        return job

    @staticmethod
    def publishJob(job):
        """DRAFT → PUBLISHED. Vérifie qu'au moins une TransportUnit existe."""
        if job.status != JobStatus.DRAFT:
            raise ValidationError("Seul un Job en DRAFT peut être publié.")

        if not job.transport_units.exists():
            raise ValidationError("Un Job doit avoir au moins une TransportUnit avant d'être publié.")

        job.status = JobStatus.PUBLISHED
        job.save(update_fields=["status", "updated_at"])

        job_published.send(
            sender=Job,
            instance=job,
            user=job.transitaireId.user,
            metadata={},
        )

        return job

    @staticmethod
    def cancelJob(job):
        """Annule un Job. Autorisé seulement en DRAFT ou PUBLISHED."""
        if job.status not in [JobStatus.DRAFT, JobStatus.PUBLISHED]:
            raise ValidationError("Seul un Job en DRAFT ou PUBLISHED peut être annulé.")

        job.status = JobStatus.CANCELLED
        job.save(update_fields=["status", "updated_at"])

        job_cancelled.send(
            sender=Job,
            instance=job,
            user=job.transitaireId.user,
            metadata={},
        )

        return job

    @staticmethod
    def computeJobStatus(job):
        """Recalcule le statut du Job depuis les statuts de ses TransportUnits."""
        units = job.transport_units.all()
        if not units.exists():
            return job

        statuses = set(units.values_list("status", flat=True))

        if statuses == {UnitStatus.COMPLETED}:
            job.status = JobStatus.COMPLETED
        elif UnitStatus.IN_PROGRESS in statuses or UnitStatus.COMPLETED in statuses:
            job.status = JobStatus.IN_PROGRESS
        elif UnitStatus.ASSIGNED in statuses:
            job.status = JobStatus.IN_PROGRESS

        job.save(update_fields=["status", "updated_at"])

        job_status_changed.send(
            sender=Job,
            instance=job,
            user=job.transitaireId.user,
            metadata={"new_status": job.status},
        )

        return job

    @staticmethod
    def overrideStatus(job, new_status):
        """Override du statut — ADMIN uniquement."""
        job.status = new_status
        job.save(update_fields=["status", "updated_at"])

        job_status_changed.send(
            sender=Job,
            instance=job,
            user=None,
            metadata={"new_status": new_status, "override": True},
        )

        return job

    @staticmethod
    def listJobsByTransitaire(transitaire):
        return Job.objects.filter(transitaireId=transitaire)

    @staticmethod
    def listJobsByImportateur(importateur):
        return Job.objects.filter(importateurId=importateur)

    @staticmethod
    def listAllJobs(filters=None):
        qs = Job.objects.all()
        if filters:
            qs = qs.filter(**filters)
        return qs


class TransportUnitService:

    @staticmethod
    def addTransportUnit(job, data):
        """
        Ajoute une TransportUnit à un Job.
        Appelle immédiatement PlanningService.planUnit() pour
        auto-assigner un TimeSlot ET un Gate.
        Le Transitaire ne choisit rien — le planning gère tout.
        """
        if job.status not in [JobStatus.DRAFT, JobStatus.PUBLISHED]:
            raise ValidationError("Impossible d'ajouter une unité à un Job annulé ou terminé.")

        unit = TransportUnit.objects.create(
            jobId=job,
            containerNumber=data["containerNumber"],
            containerType=data["containerType"],
            weight=data["weight"],
            destination=data["destination"],
            status=UnitStatus.PENDING,
        )

        # Auto-planning : TimeSlot + Gate assignés immédiatement
        from planning.services import PlanningService
        try:
            PlanningService.planUnit(unit)
        except ValidationError as exc:
            # Si aucun slot/gate dispo, on supprime l'unit et on remonte l'erreur
            unit.delete()
            raise ValidationError(str(exc))

        return unit

    @staticmethod
    def updateTransportUnit(unit, data):
        update_fields = []

        for field in ["containerNumber", "containerType", "weight", "destination"]:
            if field in data:
                setattr(unit, field, data[field])
                update_fields.append(field)

        if update_fields:
            update_fields.append("updated_at")
            unit.save(update_fields=update_fields)

        return unit

    @staticmethod
    def removeTransportUnit(unit):
        """Supprime une TransportUnit PENDING et libère son TimeSlot."""
        if unit.status != UnitStatus.PENDING:
            raise ValidationError("Seule une TransportUnit en PENDING peut être supprimée.")

        # Libère le TimeSlot si assigné
        if unit.timeSlotId_id is not None:
            from planning.services import PlanningService
            PlanningService.releaseTimeSlot(unit.timeSlotId)

        unit.delete()

    @staticmethod
    def assignDriver(unit, driver):
        """Assigne un Driver à une TransportUnit. Le driver doit être AVAILABLE."""
        if driver.status != DriverStatus.AVAILABLE:
            raise ValidationError("Le driver doit être en statut AVAILABLE.")

        unit.driverId = driver
        unit.status = UnitStatus.ASSIGNED
        unit.save(update_fields=["driverId", "status", "updated_at"])

        unit_assigned_to_driver.send(
            sender=TransportUnit,
            instance=unit,
            user=driver.userId,
            metadata={"job_id": str(unit.jobId.pk)},
        )

        return unit

    @staticmethod
    def assignTruck(unit, truck):
        """Assigne un Truck à une TransportUnit. Le truck doit être AVAILABLE."""
        if truck.status != TruckStatus.AVAILABLE:
            raise ValidationError("Le truck doit être en statut AVAILABLE.")

        unit.truckId = truck
        unit.save(update_fields=["truckId", "updated_at"])

        return unit

    @staticmethod
    def markInProgress(unit):
        """ASSIGNED → IN_PROGRESS. Appelé quand le Driver accepte."""
        if unit.status != UnitStatus.ASSIGNED:
            raise ValidationError("La TransportUnit doit être ASSIGNED pour passer IN_PROGRESS.")

        unit.status = UnitStatus.IN_PROGRESS
        unit.save(update_fields=["status", "updated_at"])

        unit_status_changed.send(
            sender=TransportUnit,
            instance=unit,
            user=unit.driverId.userId if unit.driverId else None,
            metadata={"new_status": UnitStatus.IN_PROGRESS},
        )

        JobService.computeJobStatus(unit.jobId)
        return unit

    @staticmethod
    def markCompleted(unit):
        """IN_PROGRESS → COMPLETED. Appelé quand le Driver complète."""
        if unit.status != UnitStatus.IN_PROGRESS:
            raise ValidationError("La TransportUnit doit être IN_PROGRESS pour être complétée.")

        unit.status = UnitStatus.COMPLETED
        unit.save(update_fields=["status", "updated_at"])

        unit_completed.send(
            sender=TransportUnit,
            instance=unit,
            user=unit.driverId.userId if unit.driverId else None,
            metadata={"job_id": str(unit.jobId.pk)},
        )

        JobService.computeJobStatus(unit.jobId)
        return unit

    @staticmethod
    def cancelUnit(unit):
        """Annule une TransportUnit et libère son TimeSlot."""
        if unit.status in [UnitStatus.COMPLETED, UnitStatus.CANCELLED]:
            raise ValidationError("Cette TransportUnit ne peut pas être annulée.")

        # Libère le TimeSlot
        if unit.timeSlotId_id is not None:
            from planning.services import PlanningService
            PlanningService.releaseTimeSlot(unit.timeSlotId)

        unit.status = UnitStatus.CANCELLED
        unit.save(update_fields=["status", "updated_at"])

        unit_status_changed.send(
            sender=TransportUnit,
            instance=unit,
            user=None,
            metadata={"new_status": UnitStatus.CANCELLED},
        )

        JobService.computeJobStatus(unit.jobId)
        return unit