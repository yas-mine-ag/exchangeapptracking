from typing import Optional

from core.enums import EntityStatus

from .models import PortAgent


class PortAgentService:
   
    @staticmethod
    def createProfile(user, *, fullName: str, badgeNumber: str, terminalId: str, contactPhone: str) -> PortAgent:
    
        if PortAgent.objects.filter(userId=user).exists():
            raise ValueError("Un profil PortAgent existe déjà pour cet utilisateur.")

        if PortAgent.objects.filter(badgeNumber=badgeNumber).exists():
            raise ValueError(f"Le badge '{badgeNumber}' est déjà attribué.")

        return PortAgent.objects.create(
            userId=user,
            fullName=fullName,
            badgeNumber=badgeNumber,
            terminalId=terminalId,
            contactPhone=contactPhone,
            status=EntityStatus.ACTIVE,
        )

    @staticmethod
    def updateProfile(
        port_agent: PortAgent,
        *,
        fullName: Optional[str] = None,
        terminalId: Optional[str] = None,
        contactPhone: Optional[str] = None,
    ) -> PortAgent:

        update_fields: list[str] = []

        if fullName is not None:
            port_agent.fullName = fullName
            update_fields.append("fullName")
        if terminalId is not None:
            port_agent.terminalId = terminalId
            update_fields.append("terminalId")
        if contactPhone is not None:
            port_agent.contactPhone = contactPhone
            update_fields.append("contactPhone")

        if update_fields:
            update_fields.append("updated_at")
            port_agent.save(update_fields=update_fields)

        return port_agent

   
    @staticmethod
    def suspendPortAgent(port_agent: PortAgent) -> PortAgent:
      
        if port_agent.status == EntityStatus.SUSPENDED:
            raise ValueError("Cet agent portuaire est déjà suspendu.")

        port_agent.status = EntityStatus.SUSPENDED
        port_agent.save(update_fields=["status", "updated_at"])
        return port_agent

    @staticmethod
    def activatePortAgent(port_agent: PortAgent) -> PortAgent:
        """Réactive un PortAgent suspendu (SUSPENDED → ACTIVE)."""
        if port_agent.status == EntityStatus.ACTIVE:
            raise ValueError("Cet agent portuaire est déjà actif.")

        port_agent.status = EntityStatus.ACTIVE
        port_agent.save(update_fields=["status", "updated_at"])
        return port_agent

    
    @staticmethod
    def getProfile(user) -> PortAgent:
        """Retourne le profil PortAgent lié à un User ou lève DoesNotExist."""
        return PortAgent.objects.get(userId=user)

    @staticmethod
    def listAssignedGates(port_agent: PortAgent):
        """
        Retourne les Gates actifs affectés au terminal de cet agent.

        Ne fait JAMAIS 'from apps.planning.models import Gate'.
        La relation inverse 'assigned_gates' doit être déclarée dans Gate
        (app planning) via : portAgentId = FK('port_agents.PortAgent',
        related_name='assigned_gates').

        Si l'app planning utilise terminalId comme lien (sans FK directe),
        on filtre par terminalId — aucun import inter-app requis.
        """
        return port_agent.assigned_gates.filter(isActive=True)