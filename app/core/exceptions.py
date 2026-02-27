from ninja.errors import HttpError


class PermissionDenied(HttpError):
    """Levée quand un utilisateur n'a pas le rôle requis."""
    def __init__(self, message: str = "Permission refusée."):
        super().__init__(status_code=403, message=message)


class ResourceNotOwned(HttpError):
    """Levée quand un utilisateur tente de modifier une ressource qui ne lui appartient pas."""
    def __init__(self, message: str = "Vous n'êtes pas propriétaire de cette ressource."):
        super().__init__(status_code=403, message=message)


class PartnerLinkRequired(HttpError):
    """Levée quand aucun PartnerLink actif n'existe entre un Transitaire et un Importateur."""
    def __init__(self, message: str = "Aucun partenariat actif trouvé entre ce transitaire et cet importateur."):
        super().__init__(status_code=403, message=message)