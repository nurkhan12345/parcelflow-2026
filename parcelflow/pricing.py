"""Тарифы. Паттерн «Стратегия»: каждый тариф задаёт свою формулу."""

from collections.abc import Callable

from parcelflow.models import ParcelError

BASE_PRICE = 500
PRICE_PER_KG = 100
PRICE_PER_KM = 10
EXPRESS_RATE = 1.5
BULK_RATE = 0.9
FRAGILE_FEE = 300
HEAVY_FROM_KG = 20
HEAVY_FEE = 1000

Strategy = Callable[[float], float]

TARIFFS: dict[str, Strategy] = {
    "standard": lambda base: base,
    "express": lambda base: base * EXPRESS_RATE,
    "fragile": lambda base: base + FRAGILE_FEE,
    "bulk": lambda base: base * BULK_RATE,
}


def calculate_price(tariff: str, weight: float, distance: float) -> int:
    if tariff not in TARIFFS:
        raise ParcelError("Неизвестный тариф")
    base = BASE_PRICE + weight * PRICE_PER_KG + distance * PRICE_PER_KM
    heavy_fee = HEAVY_FEE if weight > HEAVY_FROM_KG else 0
    return round(TARIFFS[tariff](base) + heavy_fee)
