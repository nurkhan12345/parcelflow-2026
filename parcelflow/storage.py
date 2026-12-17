import json
from dataclasses import asdict
from pathlib import Path

from parcelflow.models import Parcel, Status


class JsonStorage:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> list[Parcel]:
        try:
            with self.path.open(encoding="utf-8") as file:
                rows = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
        return [Parcel(**{**row, "status": Status(row["status"])}) for row in rows]

    def save(self, parcels: list[Parcel]) -> None:
        with self.path.open("w", encoding="utf-8") as file:
            json.dump([asdict(p) for p in parcels], file, ensure_ascii=False)
