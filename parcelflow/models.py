from dataclasses import dataclass
from enum import StrEnum


class Status(StrEnum):
    CREATED = "created"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class Parcel:
    id: int
    name: str
    weight: float
    distance: float
    tariff: str
    price: int
    status: Status = Status.CREATED


class ParcelError(ValueError):
    """Ошибка бизнес-правил, текст показывается пользователю."""
