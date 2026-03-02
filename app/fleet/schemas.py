import uuid
from datetime import datetime
from typing import List, Optional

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


class AssignDriverSchema(Schema):
    driverId: uuid.UUID


class TruckOutSchema(Schema):
    id: uuid.UUID
    plateNumber: str
    containerTypeSupported: str
    capacity: float
    status: str
    created_at: datetime
    updated_at: datetime


class TruckWithDriversOutSchema(TruckOutSchema):
    """Truck avec la liste des IDs des drivers associés."""
    driverIds: List[uuid.UUID]