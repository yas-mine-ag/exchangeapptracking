import uuid
from datetime import datetime
from typing import Optional, List

from ninja import Schema


# Job schemas

class JobCreateSchema(Schema):
    transitaireId: uuid.UUID
    importateurId: uuid.UUID
    deadline: datetime


class JobUpdateDeadlineSchema(Schema):
    deadline: datetime


class JobOutSchema(Schema):
    id: uuid.UUID
    transitaireId: uuid.UUID
    importateurId: uuid.UUID
    deadline: datetime
    status: str
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def resolve_transitaireId(obj):
        return obj.transitaireId_id

    @staticmethod
    def resolve_importateurId(obj):
        return obj.importateurId_id


# TransportUnit schemas

class TransportUnitCreateSchema(Schema):
    containerNumber: str
    containerType: str
    weight: float
    destination: str


class TransportUnitUpdateSchema(Schema):
    containerNumber: Optional[str] = None
    containerType: Optional[str] = None
    weight: Optional[float] = None
    destination: Optional[str] = None


class TransportUnitAssignDriverSchema(Schema):
    driverId: uuid.UUID


class TransportUnitAssignTruckSchema(Schema):
    truckId: uuid.UUID


class TransportUnitOutSchema(Schema):
    id: uuid.UUID
    jobId: uuid.UUID
    containerNumber: str
    containerType: str
    weight: float
    destination: str
    driverId: Optional[uuid.UUID] = None
    truckId: Optional[uuid.UUID] = None
    timeSlotId: Optional[uuid.UUID] = None
    gateId: Optional[uuid.UUID] = None
    status: str
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def resolve_jobId(obj):
        return obj.jobId_id

    @staticmethod
    def resolve_driverId(obj):
        return obj.driverId_id

    @staticmethod
    def resolve_truckId(obj):
        return obj.truckId_id

    @staticmethod
    def resolve_timeSlotId(obj):
        return obj.timeSlotId_id

    @staticmethod
    def resolve_gateId(obj):
        return obj.gateId_id