import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class TruckCreateSchema(Schema):
    plateNumber: str
    containerTypeSupported: str
    capacity: float


class TruckUpdateSchema(Schema):
    containerTypeSupported: Optional[str] = None
    capacity: Optional[float] = None


class TruckStatusSchema(Schema):
    status: str  # AVAILABLE | IN_REPAIR


class TruckOutSchema(Schema):
    id: uuid.UUID
    plateNumber: str
    containerTypeSupported: str
    capacity: float
    status: str
    ownerDriverId: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def resolve_ownerDriverId(obj):
        return obj.ownerDriverId_id