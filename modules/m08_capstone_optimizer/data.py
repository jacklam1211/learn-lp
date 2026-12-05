"""Datasets and result structures for Module 08: Integrated Flight & Maintenance Capstone."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CapstoneFlight:
    flight_id: str
    origin: str
    dest: str
    base_dep_min: int
    base_arr_min: int
    block_hours: float
    base_tail: str
    allowed_shifts: tuple[int, ...]


@dataclass(frozen=True)
class CapstoneTail:
    tail_id: str
    fleet: str
    start_airport: str
    init_hours: float


@dataclass(frozen=True)
class CapstoneMaintCheck:
    tail_id: str
    base: str
    after_flight: str
    before_flight: str
    start_min: int
    end_min: int


@dataclass(frozen=True)
class CapstoneAssignedLeg:
    flight_id: str
    tail_id: str
    shift_min: int
    dep_min: int
    arr_min: int


@dataclass(frozen=True)
class CapstoneData:
    tails: tuple[CapstoneTail, ...]
    flights: tuple[CapstoneFlight, ...]
    min_turnaround_min: int
    maint_bases: tuple[str, ...]
    maint_duration_min: int
    maint_cost: float
    max_hours_between_checks: float
    hangar_capacity: dict[str, int]
    operating_costs: dict[tuple[str, str], float]
    shift_penalties: dict[int, float]
    swap_penalty: float
    cancel_penalty: float
    curfews: dict[str, tuple[int, int]]
    forbidden_tail_flights: tuple[tuple[str, str], ...]
    baseline_total_cost: float


@dataclass(frozen=True)
class CapstoneResult:
    status: str
    assigned_legs: dict[str, CapstoneAssignedLeg]
    cancelled_flights: tuple[str, ...]
    tail_routes: dict[str, tuple[str, ...]]
    checks: tuple[CapstoneMaintCheck, ...]
    flight_cum_hours: dict[str, float]
    baseline_cost: float
    total_cost: float
    mip_gap: float


@dataclass(frozen=True)
class InfeasibilityReport:
    is_feasible_without_relaxation: bool
    dropped_flights: tuple[str, ...]
    hours_violations: tuple[str, ...]
    hangar_violations: tuple[str, ...]


_FLIGHTS = (
    CapstoneFlight("C01", "JFK", "ORD", 420, 600, 3.0, "N401", (-30, 0, 30)),    # D1 07:00-10:00
    CapstoneFlight("C02", "ORD", "DFW", 480, 690, 3.5, "N402", (0, 30)),         # D1 08:00-11:30
    CapstoneFlight("C03", "DFW", "ORD", 660, 810, 2.5, "N403", (0, 30)),         # D1 11:00-13:30
    CapstoneFlight("C04", "JFK", "DFW", 540, 750, 3.5, "N404", (0, 30)),         # D1 09:00-12:30
    CapstoneFlight("C05", "ORD", "JFK", 870, 1050, 3.0, "N401", (0, 30)),        # D1 14:30-17:30
    CapstoneFlight("C06", "DFW", "ORD", 750, 960, 3.5, "N402", (0, 30)),         # D1 12:30-16:00
    CapstoneFlight("C07", "ORD", "JFK", 1080, 1260, 3.0, "N403", (0, 30)),       # D1 18:00-21:00
    CapstoneFlight("C08", "DFW", "JFK", 810, 1050, 4.0, "N404", (0, 30)),        # D1 13:30-17:30
    CapstoneFlight("C09", "JFK", "LAX", 1920, 2220, 5.0, "N401", (0, 30)),       # D2 08:00-13:00
    CapstoneFlight("C10", "ORD", "LAX", 1950, 2220, 4.5, "N402", (0, 30)),       # D2 08:30-13:00
    CapstoneFlight("C11", "JFK", "LAX", 1980, 2280, 5.0, "N403", (0, 30)),       # D2 09:00-14:00
    CapstoneFlight("C12", "JFK", "ORD", 2010, 2190, 3.0, "N404", (0, 30)),       # D2 09:30-12:30
)

_TAILS = (
    CapstoneTail("N401", "A320", "JFK", init_hours=6.0),
    CapstoneTail("N402", "A320", "ORD", init_hours=3.0),
    CapstoneTail("N403", "B737", "DFW", init_hours=7.0),
    CapstoneTail("N404", "B737", "JFK", init_hours=2.0),
)


def _build_costs() -> dict[tuple[str, str], float]:
    costs: dict[tuple[str, str], float] = {}
    for t in _TAILS:
        for f in _FLIGHTS:
            if f.flight_id in {"C09", "C11"}:
                if (t.tail_id, f.flight_id) in {("N401", "C11"), ("N403", "C09")}:
                    costs[t.tail_id, f.flight_id] = 1400.0
                else:
                    costs[t.tail_id, f.flight_id] = 2200.0
            elif t.tail_id == f.base_tail:
                costs[t.tail_id, f.flight_id] = 1000.0 if f.block_hours <= 3.0 else (1100.0 if f.block_hours <= 4.0 else 1300.0)
            else:
                costs[t.tail_id, f.flight_id] = 1350.0 if f.block_hours <= 3.5 else 1500.0
    return costs


DEFAULT_DATA = CapstoneData(
    tails=_TAILS,
    flights=_FLIGHTS,
    min_turnaround_min=45,
    maint_bases=("JFK", "ORD"),
    maint_duration_min=180,
    maint_cost=600.0,
    max_hours_between_checks=10.0,
    hangar_capacity={"JFK": 1, "ORD": 1},
    operating_costs=_build_costs(),
    shift_penalties={-30: 100.0, 0: 0.0, 30: 80.0},
    swap_penalty=100.0,
    cancel_penalty=10_000.0,
    curfews={"ORD": (1270, 1440)},  # 21:10-24:00 D1 noise curfew at ORD
    forbidden_tail_flights=(("N404", "C09"),),
    baseline_total_cost=17_500.0,  # 15100 operating + 4 * 600 maint checks
)

IMPOSSIBLE_HOURS_DATA = CapstoneData(
    tails=(
        CapstoneTail("N401", "A320", "JFK", init_hours=6.0),
        CapstoneTail("N402", "A320", "ORD", init_hours=3.0),
        CapstoneTail("N403", "B737", "DFW", init_hours=8.5),  # 8.5 + 2.5 = 11.0 > 10.0!
        CapstoneTail("N404", "B737", "JFK", init_hours=2.0),
    ),
    flights=_FLIGHTS,
    min_turnaround_min=45,
    maint_bases=("JFK", "ORD"),
    maint_duration_min=180,
    maint_cost=600.0,
    max_hours_between_checks=10.0,
    hangar_capacity={"JFK": 1, "ORD": 1},
    operating_costs=_build_costs(),
    shift_penalties={-30: 100.0, 0: 0.0, 30: 80.0},
    swap_penalty=100.0,
    cancel_penalty=10_000.0,
    curfews={"ORD": (1270, 1440)},
    forbidden_tail_flights=(("N404", "C09"),),
    baseline_total_cost=17_500.0,
)
