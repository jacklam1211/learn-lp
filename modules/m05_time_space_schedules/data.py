"""Datasets and result structures for Module 05: Tail Assignment on a Fixed Schedule."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScheduledFlight:
    flight_id: str
    origin: str
    dest: str
    dep_min: int  # minutes from 00:00
    arr_min: int


@dataclass(frozen=True)
class TailSpec:
    tail_id: str
    start_airport: str


@dataclass(frozen=True)
class TailScheduleData:
    tails: tuple[TailSpec, ...]
    flights: tuple[ScheduledFlight, ...]
    min_turnaround_min: int
    operating_costs: dict[tuple[str, str], float]  # (tail_id, flight_id) -> cost


@dataclass(frozen=True)
class TailScheduleResult:
    status: str
    tail_routes: dict[str, tuple[str, ...]]  # tail_id -> ordered flight_ids
    flight_to_tail: dict[str, str]
    total_cost: float


_BASE_FLIGHTS = (
    ScheduledFlight("FL01", "JFK", "ORD", 420, 540),    # 07:00 - 09:00
    ScheduledFlight("FL02", "JFK", "DFW", 450, 630),    # 07:30 - 10:30
    ScheduledFlight("FL03", "ORD", "DFW", 480, 615),    # 08:00 - 10:15
    ScheduledFlight("FL04", "ORD", "LAX", 600, 780),    # 10:00 - 13:00
    ScheduledFlight("FL05", "DFW", "LAX", 690, 870),    # 11:30 - 14:30
    ScheduledFlight("FL06", "DFW", "JFK", 675, 900),    # 11:15 - 15:00
    ScheduledFlight("FL07", "LAX", "ORD", 840, 1080),   # 14:00 - 18:00
    ScheduledFlight("FL08", "LAX", "DFW", 930, 1170),   # 15:30 - 19:30
    ScheduledFlight("FL09", "JFK", "ORD", 960, 1080),   # 16:00 - 18:00
)

_PREFERRED = {
    "N101": {"FL01", "FL04", "FL07"},
    "N102": {"FL02", "FL05", "FL08"},
    "N103": {"FL03", "FL06", "FL09"},
}

DEFAULT_DATA = TailScheduleData(
    tails=(
        TailSpec("N101", "JFK"),
        TailSpec("N102", "JFK"),
        TailSpec("N103", "ORD"),
    ),
    flights=_BASE_FLIGHTS,
    min_turnaround_min=45,
    operating_costs={
        (t, f.flight_id): (
            (1000.0 if t == "N101" else 1050.0 if t == "N102" else 950.0)
            if f.flight_id in _PREFERRED[t]
            else 1350.0
        )
        for t in ("N101", "N102", "N103")
        for f in _BASE_FLIGHTS
    },
)
