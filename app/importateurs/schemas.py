import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class ImportateurCreateSchema(Schema):
    name: str
    impoId: str
    address: str
    contactPhone: str


class ImportateurUpdateSchema(Schema):
    name: Optional[str] = None
    address: Optional[str] = None
    contactPhone: Optional[str] = None


class ImportateurOutSchema(Schema):
    id: uuid.UUID
    name: str
    impoId: str
    address: str
    contactPhone: str
    status: str
    createdAt: datetime
    updatedAt: datetime


class PartnerLinkSummarySchema(Schema):
    """
    Résumé d'un PartnerLink retourné par listTransitaires().
    On n'expose pas Transitaire directement — couplage faible respecté.
    """
    id: uuid.UUID
    transitaireId: uuid.UUID
    contractReference: Optional[str] = None
    isActive: bool