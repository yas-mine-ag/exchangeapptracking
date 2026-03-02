from typing import Optional

from core.enums import DriverStatus, TruckStatus

from .models import Truck


class FleetService:
    """
    Service métier pour la gestion de la flotte de camions.

    Règles architecturales :
    - Classe Python pure — pas de fonctions standalone.
    - Import de drivers.Driver autorisé ici car fleet → drivers
      est une dépendance explicite dans le graphe architectural.
    - Aucun appel direct à audit/notifications → Django Signals uniquement.
    """

    # Création
    
    @staticmethod
    def registerTruck(
        requesting_driver,
        *,
        plateNumber: str,
        containerTypeSupported: str,
        capacity: float,
    ) -> Truck:
        """
        Enregistre un nouveau Truck et l'associe directement au Driver créateur.
        Un ADMIN peut passer requesting_driver=None (géré en view).
        """
        if Truck.objects.filter(plateNumber=plateNumber).exists():
            raise ValueError(f"Un camion avec la plaque '{plateNumber}' existe déjà.")

        truck = Truck.objects.create(
            plateNumber=plateNumber,
            containerTypeSupported=containerTypeSupported,
            capacity=capacity,
            status=TruckStatus.AVAILABLE,
        )

        if requesting_driver is not None:
            truck.driver.add(requesting_driver)

        return truck

    # Mise à jour
    
    @staticmethod
    def updateTruck(
        truck: Truck,
        *,
        containerTypeSupported: Optional[str] = None,
        capacity: Optional[float] = None,
    ) -> Truck:
        """
        Met à jour les champs modifiables d'un Truck.
        plateNumber est immutable — identifiant physique légal.
        """
        update_fields: list[str] = []

        if containerTypeSupported is not None:
            truck.containerTypeSupported = containerTypeSupported
            update_fields.append("containerTypeSupported")
        if capacity is not None:
            truck.capacity = capacity
            update_fields.append("capacity")

        if update_fields:
            update_fields.append("updatedAt")
            truck.save(update_fields=update_fields)

        return truck

    @staticmethod
    def deleteTruck(truck: Truck) -> None:
        """
        Supprime un Truck uniquement s'il est AVAILABLE (non en mission).
        Un Truck IN_REPAIR ou assigné à une TransportUnit active ne peut pas être supprimé.
        """
        if truck.status != TruckStatus.AVAILABLE:
            raise ValueError("Seul un camion AVAILABLE peut être supprimé.")

        # Vérification qu'aucune TransportUnit active n'est liée à ce truck.
        # Passe par la reverse relation 'transport_units' définie dans jobs.TransportUnit.
        active_units = truck.transport_units.filter(
            status__in=["ASSIGNED", "IN_PROGRESS"]
        ).exists()
        if active_units:
            raise ValueError("Ce camion est lié à une ou plusieurs TransportUnits actives.")

        truck.delete()


  # Statut
    
    @staticmethod
    def setTruckStatus(truck: Truck, new_status: str) -> Truck:
        """Change le statut du Truck (AVAILABLE ↔ IN_REPAIR). ADMIN seulement."""
        allowed = {TruckStatus.AVAILABLE, TruckStatus.IN_REPAIR}
        if new_status not in allowed:
            raise ValueError(f"Statut '{new_status}' invalide pour un Truck.")

        truck.status = new_status
        truck.save(update_fields=["status", "updatedAt"])
        return truck

    @staticmethod
    def releaseTruck(truck: Truck) -> Truck:
        """Remet un Truck à AVAILABLE après une mission. Appelé par jobs via signal."""
        truck.status = TruckStatus.AVAILABLE
        truck.save(update_fields=["status", "updatedAt"])
        return truck
  
  
  # Gestion des Drivers associés (M2M)
    
    @staticmethod
    def assignDriverToTruck(truck: Truck, driver) -> Truck:
        """
        Ajoute un Driver à la liste M2M du Truck.
        Vérifie que le Driver n'est pas SUSPENDED.
        """
        if driver.status == DriverStatus.SUSPENDED:
            raise ValueError("Un chauffeur suspendu ne peut pas être associé à un camion.")

        truck.driver.add(driver)
        return truck

    @staticmethod
    def removeDriverFromTruck(truck: Truck, driver) -> Truck:
        """Retire un Driver de la liste M2M du Truck."""
        if not truck.driver.filter(pk=driver.pk).exists():
            raise ValueError("Ce chauffeur n'est pas associé à ce camion.")

        truck.driver.remove(driver)
        return truck

      # Lecture
    
    @staticmethod
    def getTruckById(truck_id) -> Truck:
        return Truck.objects.get(pk=truck_id)

    @staticmethod
    def listMyTrucks(driver):
        """Retourne tous les Trucks associés à un Driver via M2M."""
        return driver.trucks.all()

    @staticmethod
    def listAvailableTrucks():
        """Retourne tous les Trucks AVAILABLE. Utilisé par jobs lors de l'assignation."""
        return Truck.objects.filter(status=TruckStatus.AVAILABLE)

    @staticmethod
    def isTruckOwnedByDriver(truck: Truck, driver) -> bool:
        """Vérifie qu'un Driver est bien dans la M2M du Truck — ownership check."""
        return truck.driver.filter(pk=driver.pk).exists()