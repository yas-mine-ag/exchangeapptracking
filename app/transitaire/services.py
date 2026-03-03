from django.core.exceptions import ValidationError

from core.enums import EntityStatus

from .models import Transitaire


class TransitaireService:

    @staticmethod
    def createProfile(user, data):
        if Transitaire.objects.filter(user=user).exists():
            raise ValidationError("Un profil Transitaire existe déjà pour cet utilisateur.")

        return Transitaire.objects.create(
            user=user,
            fullName=data["fullName"],
            registrationNumber=data["registrationNumber"],
            contactPhone=data["contactPhone"],
            address=data["address"],
            status=EntityStatus.PENDING,
        )

    @staticmethod
    def getProfile(user):
        return Transitaire.objects.get(user=user)

    @staticmethod
    def updateProfile(transitaire, data):
        update_fields = []

        if "fullName" in data:
            transitaire.fullName = data["fullName"]
            update_fields.append("fullName")
        if "address" in data:
            transitaire.address = data["address"]
            update_fields.append("address")
        if "contactPhone" in data:
            transitaire.contactPhone = data["contactPhone"]
            update_fields.append("contactPhone")

        if update_fields:
            update_fields.append("updated_at")
            transitaire.save(update_fields=update_fields)

        return transitaire

    @staticmethod
    def suspendTransitaire(transitaire):
        if transitaire.status == EntityStatus.SUSPENDED:
            raise ValidationError("Ce transitaire est déjà suspendu.")

        transitaire.status = EntityStatus.SUSPENDED
        transitaire.save(update_fields=["status", "updated_at"])
        return transitaire

    @staticmethod
    def activateTransitaire(transitaire):
        if transitaire.status == EntityStatus.ACTIVE:
            raise ValidationError("Ce transitaire est déjà actif.")

        transitaire.status = EntityStatus.ACTIVE
        transitaire.save(update_fields=["status", "updated_at"])
        return transitaire

    @staticmethod
    def listPartners(transitaire):
        """
        Retourne les PartnerLinks actifs du Transitaire.
        Passe par la reverse relation 'transitaire_links' définie dans PartnerLink
        (app partners) avec related_name='transitaire_links'.
        Ne fait jamais d'import direct de partners.
        """
        return transitaire.transitaire_links.filter(isActive=True)