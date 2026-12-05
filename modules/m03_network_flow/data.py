"""Datasets and result structures for Module 03: Empty Aircraft Ferry Network Flow."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FerryArc:
    origin: str
    dest: str
    cost_per_aircraft: float
    capacity: float


@dataclass(frozen=True)
class FerryNetworkData:
    airports: tuple[str, ...]
    net_supply: dict[str, float]  # >0 surplus, <0 deficit, 0 transshipment
    arcs: tuple[FerryArc, ...]


@dataclass(frozen=True)
class FerryFlowResult:
    status: str
    flows: dict[tuple[str, str], float]
    total_cost: float


DEFAULT_DATA = FerryNetworkData(
    airports=("JFK", "ORD", "DFW", "LAX", "ATL"),
    net_supply={"JFK": 3.0, "ORD": 0.0, "DFW": -2.0, "LAX": -3.0, "ATL": 2.0},
    arcs=(
        FerryArc("JFK", "ORD", 420.0, 2.0),
        FerryArc("JFK", "ATL", 380.0, 2.0),
        FerryArc("ATL", "DFW", 450.0, 3.0),
        FerryArc("ORD", "DFW", 360.0, 2.0),
        FerryArc("ORD", "LAX", 820.0, 3.0),
        FerryArc("DFW", "LAX", 510.0, 2.0),
        FerryArc("ATL", "LAX", 950.0, 2.0),
    ),
)
