"""Datasets and result structures for Module 02: Runway Slot Allocation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SlotData:
    banks: tuple[str, ...]
    demand: dict[str, float]
    slot_capacity: dict[str, float]
    operating_cost: dict[str, float]
    shortfall_penalty: dict[str, float]
    max_total_flights: float


@dataclass(frozen=True)
class SlotResult:
    status: str
    allocated: dict[str, float]
    shortfall: dict[str, float]
    total_cost: float
    slot_shadow_prices: dict[str, float]
    global_cap_shadow_price: float
    shortfall_reduced_costs: dict[str, float]


DEFAULT_DATA = SlotData(
    banks=("PEAK_AM", "MIDDAY", "PEAK_PM"),
    demand={"PEAK_AM": 24.0, "MIDDAY": 18.0, "PEAK_PM": 26.0},
    slot_capacity={"PEAK_AM": 20.0, "MIDDAY": 22.0, "PEAK_PM": 20.0},
    operating_cost={"PEAK_AM": 100.0, "MIDDAY": 90.0, "PEAK_PM": 100.0},
    shortfall_penalty={"PEAK_AM": 1200.0, "MIDDAY": 700.0, "PEAK_PM": 1400.0},
    max_total_flights=56.0,
)
