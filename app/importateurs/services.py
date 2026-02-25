from typing import Optional

from core.enums import EntityStatus
from core.exceptions import ResourceNotOwned

from .models import Importateur


class ImportateurService:
    
    @staticmethod
    def createImportateur(
        *,
        name: str,
        impoId: str,
        address: str,
        contactPhone: str,
    ) -> Importateur:
        
        if Importateur.objects.filter(impoId=impoId).exists():
            raise ValueError(f"Un importateur avec le impoId '{impoId}' existe déjà.")

        importateur = Importateur.objects.create(
            name=name,
            impoId=impoId,
            address=address,
            contactPhone=contactPhone,
            status=EntityStatus.ACTIVE,
        )
        return importateur


    @staticmethod
    def updateImportateur(
        importateur: Importateur,
        *,
        name: Optional[str] = None,
        address: Optional[str] = None,
        contactPhone: Optional[str] = None,
    ) -> Importateur:
        
        update_fields = []

        if name is not None:
            importateur.name = name
            update_fields.append("name")

        if address is not None:
            importateur.address = address
            update_fields.append("address")

        if contactPhone is not None:
            importateur.contactPhone = contactPhone
            update_fields.append("contactPhone")

        if update_fields:
            update_fields.append("updatedAt")
            importateur.save(update_fields=update_fields)

        return importateur


    @staticmethod
    def suspendImportateur(importateur: Importateur) -> Importateur:

        if importateur.status == EntityStatus.SUSPENDED:
            raise ValueError("Cet importateur est déjà suspendu.")

        importateur.status = EntityStatus.SUSPENDED
        importateur.save(update_fields=["status", "updatedAt"])
        return importateur

    @staticmethod
    def activateImportateur(importateur: Importateur) -> Importateur:
        """
        Réactive un Importateur suspendu (status → ACTIVE).
        """
        if importateur.status == EntityStatus.ACTIVE:
            raise ValueError("Cet importateur est déjà actif.")

        importateur.status = EntityStatus.ACTIVE
        importateur.save(update_fields=["status", "updatedAt"])
        return importateur

    # ------------------------------------------------------------------
    # Lecture
    # ------------------------------------------------------------------

    @staticmethod
    def getImportateur(importateur_id: str) -> Importateur:
        """Retourne un Importateur par UUID ou lève Importateur.DoesNotExist."""
        return Importateur.objects.get(pk=importateur_id)

    @staticmethod
    def listTransitaires(importateur: Importateur):
        """
        Retourne le queryset des PartnerLinks actifs liés à cet Importateur.

        On ne fait PAS 'from apps.transitaires.models import Transitaire'.
        On passe par la reverse relation de PartnerLink (définie dans l'app partners
        avec FK string 'importateurs.Importateur').

        Utilisation côté appelant :
            links = ImportateurService.listTransitaires(importateur)
            transitaire_ids = links.values_list('transitaireId', flat=True)
        """
        # La reverse relation 'partnerlink_set' est définie dans l'app partners.
        # related_name='importateur_links' doit être configuré dans PartnerLink.
        return importateur.importateur_links.filter(isActive=True).select_related()