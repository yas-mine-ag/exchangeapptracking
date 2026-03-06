from django.core.exceptions import ValidationError

from core.signals import partner_link_created, partner_link_deactivated

from .models import PartnerLink


class PartnerService:

    @staticmethod
    def linkTransitaireImportateur(transitaire, importateur, contractRef=None):
        """
        Crée un PartnerLink entre un Transitaire et un Importateur.
        Lève une erreur si le lien existe déjà (actif ou non) — pas de réactivation silencieuse.
        Émet le signal partner_link_created.
        """
        existing = PartnerLink.objects.filter(
            transitaireId=transitaire,
            importateurId=importateur,
        ).first()

        if existing:
            if existing.isActive:
                raise ValidationError("Un partenariat actif existe déjà entre ces deux entités.")
            # Lien inactif — on le réactive explicitement
            existing.isActive = True
            existing.contractReference = contractRef
            existing.save(update_fields=["isActive", "contractReference", "updated_at"])
            link = existing
        else:
            link = PartnerLink.objects.create(
                transitaireId=transitaire,
                importateurId=importateur,
                contractReference=contractRef,
                isActive=True,
            )

        partner_link_created.send(
            sender=PartnerLink,
            instance=link,
            user=transitaire.user,
            metadata={"importateur_id": str(importateur.pk)},
        )

        return link

    @staticmethod
    def unlinkPartner(transitaire, importateur):
        """
        Désactive un PartnerLink existant (soft delete).
        Lève une erreur si aucun lien actif n'existe.
        Émet le signal partner_link_deactivated.
        """
        try:
            link = PartnerLink.objects.get(
                transitaireId=transitaire,
                importateurId=importateur,
                isActive=True,
            )
        except PartnerLink.DoesNotExist:
            raise ValidationError("Aucun partenariat actif trouvé entre ces deux entités.")

        link.isActive = False
        link.save(update_fields=["isActive", "updated_at"])

        partner_link_deactivated.send(
            sender=PartnerLink,
            instance=link,
            user=transitaire.user,
            metadata={"importateur_id": str(importateur.pk)},
        )

        return link

    @staticmethod
    def validatePartner(transitaire, importateur):
        """
        Vérifie si un PartnerLink actif existe entre un Transitaire et un Importateur.
        Utilisé par JobService avant la création d'un Job.
        Retourne un bool.
        """
        return PartnerLink.objects.filter(
            transitaireId=transitaire,
            importateurId=importateur,
            isActive=True,
        ).exists()