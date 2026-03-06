import uuid
from typing import List

from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Job, TransportUnit
from .schemas import ( JobCreateSchema,JobOutSchema,JobUpdateDeadlineSchema,TransportUnitAssignDriverSchema,TransportUnitAssignTruckSchema,TransportUnitCreateSchema,TransportUnitOutSchema,TransportUnitUpdateSchema,)
from .services import JobService, TransportUnitService

job_router = Router(tags=["Jobs"])

# Helpers

def _is_owner(request, job):
    """Vérifie que le TRANSITAIRE connecté est propriétaire du Job."""
    return job.transitaireId.user == request.user


# Jobs

@job_router.post(
    "/",
    response={201: JobOutSchema, 400: dict},
    summary="Créer un Job (DRAFT)",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def create_job(request, payload: JobCreateSchema):
    from transitaire.models import Transitaire
    from importateurs.models import Importateur

    transitaire = get_object_or_404(Transitaire, pk=payload.transitaireId)
    importateur = get_object_or_404(Importateur, pk=payload.importateurId)

    if request.user.role == UserRole.TRANSITAIRE:
        if transitaire.user != request.user:
            return 403, {"detail": "Vous ne pouvez créer un Job que pour votre propre profil."}

    try:
        job = JobService.createJob(transitaire, importateur, payload.deadline)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 201, job


@job_router.get(
    "/me/",
    response=List[JobOutSchema],
    summary="Lister mes Jobs (TRANSITAIRE)",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE)
def list_my_jobs(request):
    from transitaire.models import Transitaire
    try:
        transitaire = Transitaire.objects.get(user=request.user)
    except Transitaire.DoesNotExist:
        return []

    return list(JobService.listJobsByTransitaire(transitaire))


@job_router.put(
    "/{job_id}/deadline/",
    response={200: JobOutSchema, 400: dict, 403: dict},
    summary="Modifier la deadline d'un Job",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def update_deadline(request, job_id: uuid.UUID, payload: JobUpdateDeadlineSchema):
    job = get_object_or_404(Job, pk=job_id)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    job = JobService.updateDeadline(job, payload.deadline)
    return 200, job


@job_router.post(
    "/{job_id}/publish/",
    response={200: JobOutSchema, 400: dict, 403: dict},
    summary="Publier un Job (DRAFT → PUBLISHED)",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def publish_job(request, job_id: uuid.UUID):
    job = get_object_or_404(Job, pk=job_id)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    try:
        job = JobService.publishJob(job)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, job


@job_router.post(
    "/{job_id}/cancel/",
    response={200: JobOutSchema, 400: dict, 403: dict},
    summary="Annuler un Job",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def cancel_job(request, job_id: uuid.UUID):
    job = get_object_or_404(Job, pk=job_id)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    try:
        job = JobService.cancelJob(job)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, job


@job_router.post(
    "/{job_id}/override-status/",
    response={200: JobOutSchema, 400: dict},
    summary="Override du statut d'un Job (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def override_job_status(request, job_id: uuid.UUID, new_status: str):
    job = get_object_or_404(Job, pk=job_id)

    try:
        job = JobService.overrideStatus(job, new_status)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, job


# TransportUnits

@job_router.post(
    "/{job_id}/units/",
    response={201: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Ajouter une TransportUnit à un Job",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def add_transport_unit(request, job_id: uuid.UUID, payload: TransportUnitCreateSchema):
    job = get_object_or_404(Job, pk=job_id)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    try:
        unit = TransportUnitService.addTransportUnit(job, payload.dict())
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 201, unit


@job_router.put(
    "/{job_id}/units/{unit_id}/",
    response={200: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Modifier une TransportUnit",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def update_transport_unit(request, job_id: uuid.UUID, unit_id: uuid.UUID, payload: TransportUnitUpdateSchema):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    unit = TransportUnitService.updateTransportUnit(unit, payload.dict(exclude_none=True))
    return 200, unit


@job_router.delete(
    "/{job_id}/units/{unit_id}/",
    response={200: dict, 400: dict, 403: dict},
    summary="Supprimer une TransportUnit (PENDING seulement)",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def remove_transport_unit(request, job_id: uuid.UUID, unit_id: uuid.UUID):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    try:
        TransportUnitService.removeTransportUnit(unit)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, {"detail": "TransportUnit supprimée."}


@job_router.post(
    "/{job_id}/units/{unit_id}/assign-driver/",
    response={200: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Assigner un Driver à une TransportUnit",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def assign_driver(request, job_id: uuid.UUID, unit_id: uuid.UUID, payload: TransportUnitAssignDriverSchema):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    from driver.models import Driver
    driver = get_object_or_404(Driver, pk=payload.driverId)

    try:
        unit = TransportUnitService.assignDriver(unit, driver)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, unit


@job_router.post(
    "/{job_id}/units/{unit_id}/assign-truck/",
    response={200: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Assigner un Truck à une TransportUnit",
)
@require_active_account
@require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
def assign_truck(request, job_id: uuid.UUID, unit_id: uuid.UUID, payload: TransportUnitAssignTruckSchema):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if request.user.role == UserRole.TRANSITAIRE and not _is_owner(request, job):
        return 403, {"detail": "Vous n'êtes pas propriétaire de ce Job."}

    from fleet.models import Truck
    truck = get_object_or_404(Truck, pk=payload.truckId)

    try:
        unit = TransportUnitService.assignTruck(unit, truck)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, unit


@job_router.post(
    "/{job_id}/units/{unit_id}/accept/",
    response={200: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Accepter une TransportUnit (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def accept_unit(request, job_id: uuid.UUID, unit_id: uuid.UUID):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if unit.driverId is None or unit.driverId.userId != request.user:
        return 403, {"detail": "Cette TransportUnit ne vous est pas assignée."}

    try:
        unit = TransportUnitService.markInProgress(unit)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, unit


@job_router.post(
    "/{job_id}/units/{unit_id}/complete/",
    response={200: TransportUnitOutSchema, 400: dict, 403: dict},
    summary="Marquer une TransportUnit COMPLETED (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def complete_unit(request, job_id: uuid.UUID, unit_id: uuid.UUID):
    job = get_object_or_404(Job, pk=job_id)
    unit = get_object_or_404(TransportUnit, pk=unit_id, jobId=job)

    if unit.driverId is None or unit.driverId.userId != request.user:
        return 403, {"detail": "Cette TransportUnit ne vous est pas assignée."}

    try:
        unit = TransportUnitService.markCompleted(unit)
    except ValidationError as exc:
        return 400, {"detail": str(exc)}

    return 200, unit