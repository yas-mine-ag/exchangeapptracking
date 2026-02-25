from datetime import datetime
from uuid import UUID

from ninja import Schema


# --- Inbound ---

class TimeSlotCreateIn(Schema):
    startTime: datetime
    endTime: datetime


class ReserveTimeSlotIn(Schema):
    transport_unit_id: UUID


class AssignGateIn(Schema):
    transport_unit_id: UUID


# --- Outbound ---

class TimeSlotOut(Schema):
    id: UUID
    startTime: datetime
    endTime: datetime
    isAvailable: bool
    transportUnitId: UUID | None


class GateOut(Schema):
    id: UUID
    gateNumber: str
    terminalId: str
    isActive: bool
    transportUnitId: UUID | None


class MessageOut(Schema):
    message: str


class ErrorOut(Schema):
    detail: str