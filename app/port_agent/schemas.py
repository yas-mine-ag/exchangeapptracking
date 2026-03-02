import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class PortAgentCreateSchema(Schema):
    fullName: str
    badgeNumber: str
    terminalId: str
    contactPhone: str


class PortAgentUpdateSchema(Schema):
    fullName: Optional[str] = None
    terminalId: Optional[str] = None
    contactPhone: Optional[str] = None



class PortAgentOutSchema(Schema):
    id: uuid.UUID
    fullName: str
    badgeNumber: str
    terminalId: str
    contactPhone: str
    status: str
    created_at: datetime
    updated_at: datetime


class GateSummarySchema(Schema):
    """
    Résumé d'un Gate retourné par listAssignedGates().
    Ne fait pas d'import direct de planning 
    """
    id: uuid.UUID
    gateNumber: str
    terminalId: str
    isActive: bool