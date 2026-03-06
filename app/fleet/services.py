from core.enums import TruckStatus

from .models import Truck


class FleetService:
    """
    Service métier pour la gestion de la flotte de camions.
    Un Truck appartient à un seul Driver via ownerDriverId (FK).
    """

    @staticmethod
    def registerTruck(data, owner_driver=None):
        """
        Enregistre un nouveau Truck.
        Un DRIVER devient automatiquement le owner.
        Un ADMIN peut enregistrer un Truck sans owner (owner_driver=None).
        """
        if Truck.objects.filter(plateNumber=data["plateNumber"]).exists():
            raise ValueError(f"Un camion avec la plaque '{data['plateNumber']}' existe déjà.")

        return Truck.objects.create(
            plateNumber=data["plateNumber"],
            containerTypeSupported=data["containerTypeSupported"],
            capacity=data["capacity"],
            status=TruckStatus.AVAILABLE,
            ownerDriverId=owner_driver,
        )

    @staticmethod
    def updateTruck(truck, data):
        update_fields = []

        if "containerTypeSupported" in data:
            truck.containerTypeSupported = data["containerTypeSupported"]
            update_fields.append("containerTypeSupported")
        if "capacity" in data:
            truck.capacity = data["capacity"]
            update_fields.append("capacity")

        if update_fields:
            update_fields.append("updated_at")
            truck.save(update_fields=update_fields)

        return truck

    @staticmethod
    def deleteTruck(truck):
        """Supprime un Truck uniquement s'il est AVAILABLE et sans TransportUnit active."""
        if truck.status != TruckStatus.AVAILABLE:
            raise ValueError("Seul un camion AVAILABLE peut être supprimé.")

        if truck.transport_units.filter(status__in=["ASSIGNED", "IN_PROGRESS"]).exists():
            raise ValueError("Ce camion est lié à une ou plusieurs TransportUnits actives.")

        truck.delete()

    @staticmethod
    def setTruckStatus(truck, new_status):
        """Change le statut du Truck (AVAILABLE ↔ IN_REPAIR). ADMIN seulement."""
        allowed = {TruckStatus.AVAILABLE, TruckStatus.IN_REPAIR}
        if new_status not in allowed:
            raise ValueError(f"Statut '{new_status}' invalide pour un Truck.")

        truck.status = new_status
        truck.save(update_fields=["status", "updated_at"])
        return truck

    @staticmethod
    def releaseTruck(truck):
        """Remet un Truck à AVAILABLE après une mission."""
        truck.status = TruckStatus.AVAILABLE
        truck.save(update_fields=["status", "updated_at"])
        return truck

    @staticmethod
    def getTruckById(truck_id):
        return Truck.objects.get(pk=truck_id)

    @staticmethod
    def listMyTrucks(driver):
        """Retourne tous les Trucks dont ce Driver est owner."""
        return Truck.objects.filter(ownerDriverId=driver)

    @staticmethod
    def listAvailableTrucks():
        """Retourne tous les Trucks AVAILABLE."""
        return Truck.objects.filter(status=TruckStatus.AVAILABLE)

    @staticmethod
    def isTruckOwnedByDriver(truck, driver):
        """Vérifie que le Driver est bien le owner du Truck."""
        return truck.ownerDriverId_id == driver.pk