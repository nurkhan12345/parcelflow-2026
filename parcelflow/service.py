from parcelflow.models import Parcel, ParcelError, Status
from parcelflow.pricing import calculate_price
from parcelflow.storage import JsonStorage

MAX_WEIGHT_KG = 100
MAX_DISTANCE_KM = 5000

TRANSITIONS: dict[Status, set[Status]] = {
    Status.CREATED: {Status.IN_TRANSIT, Status.CANCELLED},
    Status.IN_TRANSIT: {Status.DELIVERED},
}


def parse_number(value: object) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ParcelError("Вес и расстояние должны быть числами") from error


class ParcelService:
    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def list_parcels(self) -> list[Parcel]:
        return self.storage.load()

    def create(
        self, name: str, weight: object, distance: object, tariff: str
    ) -> Parcel:
        kg, km = parse_number(weight), parse_number(distance)
        if not name.strip():
            raise ParcelError("Укажите получателя")
        if not 0 < kg <= MAX_WEIGHT_KG:
            raise ParcelError(f"Вес должен быть от 0 до {MAX_WEIGHT_KG} кг")
        if not 0 < km <= MAX_DISTANCE_KM:
            raise ParcelError(f"Расстояние должно быть от 0 до {MAX_DISTANCE_KM} км")
        price = calculate_price(tariff, kg, km)
        parcels = self.storage.load()
        parcel = Parcel(len(parcels) + 1, name.strip(), kg, km, tariff, price)
        self.storage.save([*parcels, parcel])
        return parcel

    def change_status(self, parcel_id: int, status: str) -> Parcel:
        parcels = self.storage.load()
        parcel = next((p for p in parcels if p.id == parcel_id), None)
        if parcel is None:
            raise ParcelError("Посылка не найдена")
        if status not in TRANSITIONS.get(parcel.status, set()):
            raise ParcelError(f"Нельзя сменить статус {parcel.status} на {status}")
        parcel.status = Status(status)
        self.storage.save(parcels)
        return parcel
