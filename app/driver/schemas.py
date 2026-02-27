import uuid
from datetime import datetime
from typing import Optional

from ninja import Schema


class DriverCreateSchema(Schema):
    fullName: str
    licenseNumber: str
    phone: str


class DriverUpdateSchema(Schema):
    fullName: Optional[str] = None
    phone: Optional[str] = None


class DriverStatusSchema(Schema):
    status: str  # AVAILABLE | BUSY


class DriverOutSchema(Schema):
    id: uuid.UUID
    fullName: str
    licenseNumber: str
    phone: str
    status: str
    created_at: datetime
    updated_at: datetime