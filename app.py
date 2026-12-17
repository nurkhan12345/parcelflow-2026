import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from parcelflow.models import Parcel, ParcelError
from parcelflow.service import ParcelService
from parcelflow.storage import JsonStorage

app = FastAPI()
service = ParcelService(JsonStorage(os.getenv("PARCEL_DB", "parcels.json")))
PAGE = Path(__file__).parent / "templates" / "index.html"


@app.exception_handler(ParcelError)
def on_parcel_error(_: Request, error: ParcelError) -> JSONResponse:
    return JSONResponse({"error": str(error)}, status_code=400)


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE.read_text(encoding="utf-8")


@app.get("/api/parcels")
def list_parcels() -> list[Parcel]:
    return service.list_parcels()


@app.post("/api/parcels")
def create(data: dict) -> Parcel:
    return service.create(
        str(data.get("name", "")),
        data.get("weight"),
        data.get("distance"),
        str(data.get("tariff")),
    )


@app.post("/api/parcels/{parcel_id}/status")
def change_status(parcel_id: int, data: dict) -> Parcel:
    return service.change_status(parcel_id, str(data.get("status")))
