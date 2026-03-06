import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class PartnerLinkCreateSchema(Schema):
    transitaireId: uuid.UUID
    importateurId: uuid.UUID
    contractReference: Optional[str] = None


class PartnerLinkOutSchema(Schema):
    id: uuid.UUID
    transitaireId: uuid.UUID  
    importateurId: uuid.UUID
    contractReference: Optional[str] = None
    isActive: bool
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def resolve_transitaireId(obj):
        return obj.transitaireId_id

    @staticmethod
    def resolve_importateurId(obj):
        return obj.importateurId_id
class PartnerLinkDeactivateSchema(Schema):
    transitaireId: uuid.UUID
    importateurId: uuid.UUID


class MessageSchema(Schema):
    message: str
    link_id: Optional[uuid.UUID] = None