import pytest

from parcelflow.models import ParcelError, Status
from parcelflow.pricing import calculate_price
from parcelflow.service import ParcelService
from parcelflow.storage import JsonStorage


@pytest.fixture
def service(tmp_path):
    return ParcelService(JsonStorage(tmp_path / "db.json"))


@pytest.mark.parametrize(
    ("tariff", "price"),
    [("standard", 1700), ("express", 2550), ("fragile", 2000), ("bulk", 1530)],
)
def test_tariffs(tariff, price):
    assert calculate_price(tariff, 2, 100) == price


@pytest.mark.parametrize(("weight", "price"), [(20, 2600), (21, 3700)])
def test_heavy_fee_boundary(weight, price):
    assert calculate_price("standard", weight, 10) == price


@pytest.mark.parametrize(
    ("name", "weight", "distance", "tariff"),
    [
        ("", 1, 1, "standard"),
        ("Али", 0, 1, "standard"),
        ("Али", 101, 1, "standard"),
        ("Али", 1, 5001, "standard"),
        ("Али", "abc", 1, "standard"),
        ("Али", 1, 1, "rocket"),
    ],
)
def test_invalid_input_is_not_saved(service, name, weight, distance, tariff):
    with pytest.raises(ParcelError):
        service.create(name, weight, distance, tariff)
    assert service.list_parcels() == []


def test_max_values_allowed(service):
    assert service.create("Али", 100, 5000, "standard").id == 1


def test_delivery_flow_is_persisted(service):
    service.create("Али", 1, 1, "standard")
    service.change_status(1, "in_transit")
    service.change_status(1, "delivered")
    assert service.list_parcels()[0].status == Status.DELIVERED


def test_cannot_skip_transit(service):
    service.create("Али", 1, 1, "standard")
    with pytest.raises(ParcelError, match="Нельзя"):
        service.change_status(1, "delivered")


def test_missing_parcel(service):
    with pytest.raises(ParcelError, match="не найдена"):
        service.change_status(99, "in_transit")


def test_broken_database_gives_empty_list(tmp_path):
    path = tmp_path / "db.json"
    path.write_text("{oops", encoding="utf-8")
    assert JsonStorage(path).load() == []
