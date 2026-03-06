import uuid
from typing import List

from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Truck
from .schemas import TruckCreateSchema, TruckOutSchema, TruckStatusSchema, TruckUpdateSchema
from .services import FleetService

fleet_router = Router(tags=["Fleet"])


def _get_driver(request):
    """Helper — récupère le profil Driver du user connecté."""
    return request.user.driver_profile


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------


@fleet_router.post(
    "/",
    response={201: TruckOutSchema, 400: dict, 409: dict},
    summary="Enregistrer un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def register_truck(request, payload: TruckCreateSchema):
    owner_driver = None
    if request.user.role == UserRole.DRIVER:
        try:
            owner_driver = _get_driver(request)
        except Exception:
            return 400, {"detail": "Profil Driver introuvable pour cet utilisateur."}

    try:
        truck = FleetService.registerTruck(payload.dict(), owner_driver=owner_driver)
    except ValueError as exc:
        return 409, {"detail": str(exc)}

    return 201, truck


# ---------------------------------------------------------------------------
# Mes camions (DRIVER)
# ---------------------------------------------------------------------------


@fleet_router.get(
    "/me/",
    response=List[TruckOutSchema],
    summary="Lister ses propres Trucks (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def list_my_trucks(request):
    try:
        driver = _get_driver(request)
    except Exception:
        return []

    return list(FleetService.listMyTrucks(driver))


# ---------------------------------------------------------------------------
# Disponibles
# ---------------------------------------------------------------------------


@fleet_router.get(
    "/available/",
    response=List[TruckOutSchema],
    summary="Lister les Trucks disponibles (ADMIN | TRANSITAIRE)",
)
@require_active_account
@require_role(UserRole.ADMIN, UserRole.TRANSITAIRE)
def list_available_trucks(request):
    return list(FleetService.listAvailableTrucks())


# ---------------------------------------------------------------------------
# Détail & Mise à jour
# ---------------------------------------------------------------------------


@fleet_router.get(
    "/{truck_id}/",
    response={200: TruckOutSchema, 403: dict, 404: dict},
    summary="Détail d'un Truck (DRIVER own | ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def get_truck(request, truck_id: uuid.UUID):
    try:
        truck = FleetService.getTruckById(truck_id)
    except Truck.DoesNotExist:
        return 404, {"detail": "Camion introuvable."}

    if request.user.role == UserRole.DRIVER:
        driver = _get_driver(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 403, {"detail": "Vous n'êtes pas autorisé à voir ce camion."}

    return 200, truck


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

    if request.user.role == UserRole.DRIVER:
        driver = _get_driver(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 403, {"detail": "Vous n'êtes pas autorisé à modifier ce camion."}

    truck = FleetService.updateTruck(truck, payload.dict(exclude_none=True))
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

    if request.user.role == UserRole.DRIVER:
        driver = _get_driver(request)
        if not FleetService.isTruckOwnedByDriver(truck, driver):
            return 403, {"detail": "Vous n'êtes pas autorisé à supprimer ce camion."}

    try:
        FleetService.deleteTruck(truck)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 204, None


# ---------------------------------------------------------------------------
# Administration
# ---------------------------------------------------------------------------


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