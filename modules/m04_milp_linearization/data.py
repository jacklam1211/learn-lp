"""Datasets and result structures for Module 04: Fleet Assignment & Hangar Opening."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FlightSpec:
    flight_id: str
    origin: str
    dest: str


@dataclass(frozen=True)
class FleetHangarData:
    flights: tuple[FlightSpec, ...]
    fleets: tuple[str, ...]
    fleet_max_flights: dict[str, int]
    operating_costs: dict[tuple[str, str], float]  # (flight_id, fleet) -> cost
    forbidden_pairs: tuple[tuple[str, str], ...]
    hangar_required_fleet: str
    hangar_airports: tuple[str, ...]
    hangar_fixed_costs: dict[str, float]


@dataclass(frozen=True)
class FleetHangarResult:
    status: str
    assigned_fleet: dict[str, str]
    open_hangars: tuple[str, ...]
    operating_cost: float
    hangar_cost: float
    total_cost: float


DEFAULT_DATA = FleetHangarData(
    flights=(
        FlightSpec("F0", "JFK", "ORD"),
        FlightSpec("F1", "BOS", "ORD"),
        FlightSpec("F2", "JFK", "DFW"),
        FlightSpec("F3", "ATL", "DFW"),
        FlightSpec("F4", "ORD", "LAX"),
        FlightSpec("F5", "DFW", "LAX"),
    ),
    fleets=("A320", "B737"),
    fleet_max_flights={"A320": 4, "B737": 4},
    operating_costs={
        ("F0", "A320"): 4200.0, ("F0", "B737"): 4500.0,
        ("F1", "A320"): 3900.0, ("F1", "B737"): 4100.0,
        ("F2", "A320"): 5100.0, ("F2", "B737"): 4600.0,
        ("F3", "A320"): 4900.0, ("F3", "B737"): 4400.0,
        ("F4", "A320"): 5300.0, ("F4", "B737"): 5600.0,
        ("F5", "A320"): 5200.0, ("F5", "B737"): 5000.0,
    },
    forbidden_pairs=(("F1", "A320"), ("F4", "B737")),
    hangar_required_fleet="B737",
    hangar_airports=("ORD", "DFW", "LAX"),
    hangar_fixed_costs={"ORD": 1500.0, "DFW": 1500.0, "LAX": 1800.0},
)
