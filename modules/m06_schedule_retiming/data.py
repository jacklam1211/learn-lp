"""Datasets and result structures for Module 06: Schedule Retiming & Tail Swaps."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BaselineFlight:
    flight_id: str
    origin: str
    dest: str
    base_dep_min: int
    base_arr_min: int
    base_tail: str
    allowed_shifts: tuple[int, ...]


@dataclass(frozen=True)
class TailInfo:
    tail_id: str
    start_airport: str


@dataclass(frozen=True)
class RetimingData:
    tails: tuple[TailInfo, ...]
    flights: tuple[BaselineFlight, ...]
    min_turnaround_min: int
    operating_costs: dict[tuple[str, str], float]  # (tail_id, flight_id) -> cost
    shift_penalties: dict[int, float]  # abs/exact shift -> penalty
    swap_penalty: float
    cancel_penalty: float
    curfews: dict[str, tuple[int, int]]  # airport -> [start_min, end_min) forbidden
    forbidden_tail_flights: tuple[tuple[str, str], ...]  # (tail_id, flight_id)


@dataclass(frozen=True)
class AssignedLeg:
    flight_id: str
    tail_id: str
    shift_min: int
    dep_min: int
    arr_min: int


@dataclass(frozen=True)
class RetimingResult:
    status: str
    assigned_legs: dict[str, AssignedLeg]
    cancelled_flights: tuple[str, ...]
    baseline_cost: float
    total_cost: float


_FLIGHTS = (
    BaselineFlight("F1", "JFK", "ORD", 390, 510, "N201", (-30, 0, 30)),        # 06:30 - 08:30
    BaselineFlight("F2", "ORD", "DFW", 600, 735, "N201", (-30, 0, 30, 60)),    # 10:00 - 12:15
    BaselineFlight("F3", "ORD", "DFW", 480, 615, "N202", (0, 30)),             # 08:00 - 10:15
    BaselineFlight("F4", "DFW", "LAX", 690, 870, "N202", (0, 30, 60)),         # 11:30 - 14:30
    BaselineFlight("F5", "DFW", "JFK", 810, 1050, "N201", (0, 30)),            # 13:30 - 17:30
    BaselineFlight("F6", "LAX", "ORD", 930, 1170, "N202", (0, 30, 60, 120)),   # 15:30 - 19:30
)

DEFAULT_DATA = RetimingData(
    tails=(
        TailInfo("N201", "JFK"),
        TailInfo("N202", "ORD"),
    ),
    flights=_FLIGHTS,
    min_turnaround_min=45,
    operating_costs={
        ("N201", "F1"): 1000.0, ("N202", "F1"): 1400.0,
        ("N201", "F2"): 1400.0, ("N202", "F2"): 1100.0,
        ("N201", "F3"): 1400.0, ("N202", "F3"): 1000.0,
        ("N201", "F4"): 1000.0, ("N202", "F4"): 1500.0,
        ("N201", "F5"): 2400.0, ("N202", "F5"): 1200.0,
        ("N201", "F6"): 1000.0, ("N202", "F6"): 1500.0,
    },
    shift_penalties={-30: 100.0, 0: 0.0, 30: 80.0, 60: 150.0, 120: 400.0},
    swap_penalty=100.0,
    cancel_penalty=5000.0,
    curfews={"ORD": (1260, 1440)},  # 21:00 - 24:00 noise curfew at ORD (blocks +120 on F6 -> 21:30)
    forbidden_tail_flights=(("N202", "F1"),),
)
