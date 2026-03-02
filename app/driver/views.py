from ninja import Router

from core.enums import UserRole
from core.permissions import require_active_account, require_role

from .models import Driver
from .schemas import (DriverCreateSchema, DriverOutSchema, DriverStatusSchema, DriverUpdateSchema,)
from .services import DriverService


driver_router = Router(tags=["Drivers"])


# Création de profil


@driver_router.post(
    "/",
    response={201: DriverOutSchema, 409: dict},
    summary="Créer un profil Driver (self ou ADMIN)",
)
@require_active_account
@require_role(UserRole.DRIVER, UserRole.ADMIN)
def create_driver_profile(request, payload: DriverCreateSchema):
    try:
        driver = DriverService.createDriverProfile(request.user, **payload.dict())
    except ValueError as exc:
        return 409, {"detail": str(exc)}

    return 201, driver


# Profil perso


@driver_router.get(
    "/me/",
    response={200: DriverOutSchema, 404: dict},
    summary="Voir son propre profil (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def get_my_profile(request):
    try:
        driver = DriverService.getProfile(request.user)
    except Driver.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    return 200, driver


@driver_router.put(
    "/me/",
    response={200: DriverOutSchema, 400: dict, 404: dict},
    summary="Modifier son propre profil (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def update_my_profile(request, payload: DriverUpdateSchema):
    try:
        driver = DriverService.getProfile(request.user)
    except Driver.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    driver = DriverService.updateDriverProfile(driver, **payload.dict(exclude_none=True))
    return 200, driver


# Statut


@driver_router.patch(
    "/me/status/",
    response={200: DriverOutSchema, 400: dict, 404: dict},
    summary="Changer son statut AVAILABLE/BUSY (DRIVER self)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def change_my_status(request, payload: DriverStatusSchema):
    """
    Ownership garanti : on tire le profil via request.user directement.
    Un Driver ne peut jamais changer le statut d'un autre.
    """
    try:
        driver = DriverService.getProfile(request.user)
    except Driver.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    try:
        driver = DriverService.changeDriverStatus(driver, payload.status)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, driver


# TransportUnits assignées


@driver_router.get(
    "/me/units/",
    response={200: list, 404: dict},
    summary="Lister ses TransportUnits assignées (DRIVER)",
)
@require_active_account
@require_role(UserRole.DRIVER)
def list_my_units(request):
    """
    Retourne les TransportUnits ASSIGNED/IN_PROGRESS via reverse relation.
    Pas d'import vers jobs — couplage faible respecté.
    """
    try:
        driver = DriverService.getProfile(request.user)
    except Driver.DoesNotExist:
        return 404, {"detail": "Profil introuvable."}

    units = DriverService.listAssignedUnits(driver)
    return 200, list(units.values("id", "containerNumber", "containerType", "status", "destination"))


# Administration (ADMIN uniquement)


@driver_router.get(
    "/{driver_id}/",
    response={200: DriverOutSchema, 404: dict},
    summary="Voir le profil d'un Driver (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def get_driver(request, driver_id):
    try:
        driver = DriverService.getDriverById(driver_id)
    except Driver.DoesNotExist:
        return 404, {"detail": "Driver introuvable."}

    return 200, driver


@driver_router.post(
    "/{driver_id}/suspend/",
    response={200: DriverOutSchema, 400: dict, 404: dict},
    summary="Suspendre un Driver (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def suspend_driver(request, driver_id):
    try:
        driver = DriverService.getDriverById(driver_id)
    except Driver.DoesNotExist:
        return 404, {"detail": "Driver introuvable."}

    try:
        driver = DriverService.suspendDriver(driver)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, driver


@driver_router.post(
    "/{driver_id}/unsuspend/",
    response={200: DriverOutSchema, 400: dict, 404: dict},
    summary="Réactiver un Driver (ADMIN)",
)
@require_active_account
@require_role(UserRole.ADMIN)
def unsuspend_driver(request, driver_id):
    try:
        driver = DriverService.getDriverById(driver_id)
    except Driver.DoesNotExist:
        return 404, {"detail": "Driver introuvable."}

    try:
        driver = DriverService.unsuspendDriver(driver)
    except ValueError as exc:
        return 400, {"detail": str(exc)}

    return 200, driver