from typing import Optional

from core.enums import DriverStatus
from core.exceptions import ResourceNotOwned

from .models import Driver


class DriverService:
    """
    Service métier pour la gestion des Drivers indépendants.

    Règles architecturales :
    - Classe Python pure — pas de fonctions standalone.
    - Aucun appel direct à audit/notifications → Django Signals uniquement.
    - Pas d'import vers fleet — la relation M2M est définie dans fleet.Truck.
    """
   # Création
   
    @staticmethod
    def createDriverProfile(user, *, fullName: str, licenseNumber: str, phone: str) -> Driver:
        """
        Crée le profil Driver pour un User existant avec role=DRIVER.
        Un User ne peut avoir qu'un seul profil Driver.
        """
        if Driver.objects.filter(userId=user).exists():
            raise ValueError("Un profil Driver existe déjà pour cet utilisateur.")

        if Driver.objects.filter(licenseNumber=licenseNumber).exists():
            raise ValueError(f"Le permis '{licenseNumber}' est déjà enregistré.")

        return Driver.objects.create(
            userId=user,
            fullName=fullName,
            licenseNumber=licenseNumber,
            phone=phone,
            status=DriverStatus.AVAILABLE,
        )

    # Mise à jour
   
    @staticmethod
    def updateDriverProfile(
        driver: Driver,
        *,
        fullName: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> Driver:
        """
        Met à jour les champs modifiables.
        licenseNumber est immutable après création (document officiel).
        """
        update_fields: list[str] = []

        if fullName is not None:
            driver.fullName = fullName
            update_fields.append("fullName")
        if phone is not None:
            driver.phone = phone
            update_fields.append("phone")

        if update_fields:
            update_fields.append("updated_at")
            driver.save(update_fields=update_fields)

        return driver

     # Gestion du statut
    
    @staticmethod
    def changeDriverStatus(driver: Driver, new_status: str) -> Driver:
        """
        Change le statut du Driver (AVAILABLE ↔ BUSY).
        Seul le Driver lui-même peut changer son statut — ownership vérifié en view.
        Un Driver SUSPENDED ne peut pas changer son statut.
        """
        if driver.status == DriverStatus.SUSPENDED:
            raise ValueError("Un chauffeur suspendu ne peut pas modifier son statut.")

        allowed = {DriverStatus.AVAILABLE, DriverStatus.BUSY}
        if new_status not in allowed:
            raise ValueError(f"Statut '{new_status}' non autorisé via cette action.")

        driver.status = new_status
        driver.save(update_fields=["status", "updated_at"])
        return driver

    @staticmethod
    def suspendDriver(driver: Driver) -> Driver:
        """Suspend un Driver. ADMIN seulement."""
        if driver.status == DriverStatus.SUSPENDED:
            raise ValueError("Ce chauffeur est déjà suspendu.")

        driver.status = DriverStatus.SUSPENDED
        driver.save(update_fields=["status", "updated_at"])
        return driver

    @staticmethod
    def unsuspendDriver(driver: Driver) -> Driver:
        """Réactive un Driver suspendu. ADMIN seulement."""
        if driver.status != DriverStatus.SUSPENDED:
            raise ValueError("Ce chauffeur n'est pas suspendu.")

        driver.status = DriverStatus.AVAILABLE
        driver.save(update_fields=["status", "updated_at"])
        return driver

      # Lecture
    
    @staticmethod
    def getProfile(user) -> Driver:
        """Retourne le profil Driver lié à un User ou lève DoesNotExist."""
        return Driver.objects.get(userId=user)

    @staticmethod
    def getDriverById(driver_id) -> Driver:
        return Driver.objects.get(pk=driver_id)

    @staticmethod
    def listAvailableDrivers():
        """Retourne tous les Drivers disponibles. Utilisé par jobs lors de l'assignation."""
        return Driver.objects.filter(status=DriverStatus.AVAILABLE)

    @staticmethod
    def listAssignedUnits(driver: Driver):
        """
        Retourne les TransportUnits assignées à ce Driver.
        Ne fait pas d'import vers jobs — passe par la reverse relation
        'transport_units' définie dans jobs.TransportUnit avec
        related_name='transport_units' sur le FK driverId.
        """
        return driver.transport_units.filter(
            status__in=["ASSIGNED", "IN_PROGRESS"]
        ).select_related()