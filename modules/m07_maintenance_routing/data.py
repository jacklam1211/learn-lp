"""Datasets and result structures for Module 07: Maintenance Routing & Flight-Hour Reset."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MaintFlight:
    flight_id: str
    origin: str
    dest: str
    dep_min: int
    arr_min: int
    block_hours: float


@dataclass(frozen=True)
class MaintTail:
    tail_id: str
    start_airport: str
    init_hours: float


@dataclass(frozen=True)
class MaintenanceCheck:
    tail_id: str
    base: str
    after_flight: str
    before_flight: str
    start_min: int
    end_min: int


@dataclass(frozen=True)
class MaintenanceData:
    tails: tuple[MaintTail, ...]
    flights: tuple[MaintFlight, ...]
    min_turnaround_min: int
    maint_bases: tuple[str, ...]
    maint_duration_min: int
    maint_cost: float
    max_hours_between_checks: float
    hangar_capacity: dict[str, int]
    operating_costs: dict[tuple[str, str], float]


@dataclass(frozen=True)
class MaintenanceResult:
    status: str
    tail_routes: dict[str, tuple[str, ...]]
    checks: tuple[MaintenanceCheck, ...]
    flight_cum_hours: dict[str, float]  # flight_id -> cumulative hours immediately after flight
    operating_cost: float
    maint_cost: float
    total_cost: float


_FLIGHTS = (
    MaintFlight("M01", "JFK", "ORD", 420, 600, 3.0),     # D1 07:00-10:00
    MaintFlight("M02", "ORD", "DFW", 480, 690, 3.5),     # D1 08:00-11:30
    MaintFlight("M03", "ORD", "JFK", 870, 1050, 3.0),    # D1 14:30-17:30
    MaintFlight("M04", "DFW", "ORD", 750, 960, 3.5),     # D1 12:30-16:00
    MaintFlight("M05", "JFK", "LAX", 1920, 2220, 5.0),   # D2 08:00-13:00
    MaintFlight("M06", "ORD", "LAX", 1950, 2220, 4.5),   # D2 08:30-13:00
    MaintFlight("M07", "LAX", "JFK", 2280, 2580, 5.0),   # D2 14:00-19:00
    MaintFlight("M08", "LAX", "ORD", 2310, 2580, 4.5),   # D2 14:30-19:00
)

DEFAULT_DATA = MaintenanceData(
    tails=(
        MaintTail("N301", "JFK", init_hours=6.0),
        MaintTail("N302", "ORD", init_hours=3.0),
    ),
    flights=_FLIGHTS,
    min_turnaround_min=45,
    maint_bases=("JFK", "ORD"),
    maint_duration_min=180,
    maint_cost=600.0,
    max_hours_between_checks=10.0,
    hangar_capacity={"JFK": 1, "ORD": 1},
    operating_costs={(t, f.flight_id): 1000.0 for t in ("N301", "N302") for f in _FLIGHTS},
)
