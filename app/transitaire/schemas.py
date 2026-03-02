import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class TransitaireCreateSchema(Schema):
    fullName: str
    registrationNumber: str
    contactPhone: str
    address: str


class TransitaireUpdateSchema(Schema):
    fullName: Optional[str] = None
    address: Optional[str] = None
    contactPhone: Optional[str] = None


class TransitaireOutSchema(Schema):
    id: uuid.UUID
    fullName: str
    registrationNumber: str
    contactPhone: str
    address: str
    status: str
    is_verified: bool
    verified_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class PartnerLinkSummarySchema(Schema):
    id: uuid.UUID
    importateurId: uuid.UUID
    contractReference: Optional[str] = None
    isActive: bool