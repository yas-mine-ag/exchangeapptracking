import uuid
from typing import List

from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Truck
from .schemas import (AssignDriverSchema,TruckCreateSchema,TruckOutSchema,TruckStatusSchema,TruckUpdateSchema, TruckWithDriversOutSchema,)
from .services import FleetService


fleet_router = Router(tags=["Fleet"])


def _get_driver_profile(request):
    """Helper : récupère le profil Driver de l'utilisateur connecté."""
    return request.user.driver_profile


# Enregistrement


@fleet_router.post(
    "/",
    response={201: TruckOutSchema, 400: dict, 409: dict},
    summary="Enregistrer un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def register_truck(request, payload: TruckCreateSchema):
    """
    Un DRIVER enregistre un Truck et devient automatiquement le premier driver associé.
    Un ADMIN peut enregistrer un Truck sans driver associé d'office.
    """
    requesting_driver = None
    if not request.user.is_staff:
        try:
            requesting_driver = _get_driver_profile(request)
        except Exception:
            return 400, {"detail": "Profil Driver introuvable pour cet utilisateur."}

    try:
        truck = FleetService.registerTruck(requesting_driver, **payload.dict())
    except ValueError as exc:
        return 409, {"detail": str(exc)}

    return 201, truck


# Mes camions (DRIVER)


@fleet_router.get(
    "/me/",
    response=List[TruckOutSchema],
    summary="Lister ses propres Trucks (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def list_my_trucks(request):
    try:
        driver = _get_driver_profile(request)
    except Exception:
        return []

    return list(FleetService.listMyTrucks(driver))


# Détail & Mise à jour


@fleet_router.get(
    "/{truck_id}/",
    response={200: TruckWithDriversOutSchema, 404: dict},
    summary="Détail d'un Truck avec ses Drivers (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def get_truck(request, truck_id: uuid.UUID):
    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    # Ownership check pour DRIVER
    if not request.user.is_staff:
        driver = _get_driver_profile(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 404, {"detail": "Camion introuvable."}  # 404 intentionnel, pas 403

    driver_ids = list(truck.drivers.values_list("id", flat=True))
    return 200, {**TruckOutSchema.from_orm(truck).dict(), "driverIds": driver_ids}


@fleet_router.put(
    "/{truck_id}/",
    response={200: TruckOutSchema, 400: dict, 403: dict, 404: dict},
    summary="Modifier un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def update_truck(request, truck_id: uuid.UUID, payload: TruckUpdateSchema):
    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    if not request.user.is_staff:
        driver = _get_driver_profile(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 403, {"detail": "Vous n'êtes pas autorisé à modifier ce camion."}

    truck = FleetService.updateTruck(truck, **payload.dict(exclude_none=True))
    return 200, truck


@fleet_router.delete(
    "/{truck_id}/",
    response={204: None, 400: dict, 403: dict, 404: dict},
    summary="Supprimer un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def delete_truck(request, truck_id: uuid.UUID):
    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    if not request.user.is_staff:
        driver = _get_driver_profile(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 403, {"detail": "Vous n'êtes pas autorisé à supprimer ce camion."}

    try:
        FleetService.deleteTruck(truck)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 204, None


# Gestion M2M Drivers ↔ Trucks


@fleet_router.post(
    "/{truck_id}/drivers/",
    response={200: TruckOutSchema, 400: dict, 403: dict, 404: dict},
    summary="Associer un Driver à un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def assign_driver(request, truck_id: uuid.UUID, payload: AssignDriverSchema):
    from drivers.models import Driver

    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    if not request.user.is_staff:
        requester = _get_driver_profile(request)
        if not FleetService.isTruckOwnedByDriver(truck, requester):
            return 403, {"detail": "Vous n'êtes pas autorisé à modifier ce camion."}

    try:
        driver_to_add = Driver.objects.get(pk=payload.driverId)
    except Driver.DoesNotExist:
        return 404, {"detail": "Driver introuvable."}

    try:
        truck = FleetService.assignDriverToTruck(truck, driver_to_add)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, truck


@fleet_router.delete(
    "/{truck_id}/drivers/{driver_id}/",
    response={200: TruckOutSchema, 400: dict, 403: dict, 404: dict},
    summary="Retirer un Driver d'un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def remove_driver(request, truck_id: uuid.UUID, driver_id: uuid.UUID):
    from drivers.models import Driver

    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    if not request.user.is_staff:
        requester = _get_driver_profile(request)
        if not FleetService.isTruckOwnedByDriver(truck, requester):
            return 403, {"detail": "Vous n'êtes pas autorisé à modifier ce camion."}

    try:
        driver_to_remove = Driver.objects.get(pk=driver_id)
    except Driver.DoesNotExist:
        return 404, {"detail": "Driver introuvable."}

    try:
        truck = FleetService.removeDriverFromTruck(truck, driver_to_remove)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, truck


# Administration (ADMIN uniquement)

@fleet_router.patch(
    "/{truck_id}/status/",
    response={200: TruckOutSchema, 400: dict, 404: dict},
    summary="Changer le statut d'un Truck (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def set_truck_status(request, truck_id: uuid.UUID, payload: TruckStatusSchema):
    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    try:
        truck = FleetService.setTruckStatus(truck, payload.status)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, truck


@fleet_router.get(
    "/available/",
    response=List[TruckOutSchema],
    summary="Lister les Trucks disponibles (ADMIN | TRANSITAIRE via jobs)",
)
@require_active_account
@require_role(UserRole.ADMIN, UserRole.TRANSITAIRE)
def list_available_trucks(request):
    return list(FleetService.listAvailableTrucks())