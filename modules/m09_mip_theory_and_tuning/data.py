"""Datasets and result structures for Module 09: MIP Theory & Symmetry Breaking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MaintenanceBaseData:
    aircraft: tuple[str, ...]
    bases: tuple[str, ...]
    base_fixed_costs: dict[str, float]
    max_aircraft_per_base: int
    assignment_costs: dict[tuple[str, str], float]


@dataclass(frozen=True)
class RelaxationComparisonResult:
    status: str
    milp_optimal_cost: float
    weak_lp_bound: float
    tight_lp_bound: float
    weak_gap_pct: float
    tight_gap_pct: float
    weak_bb_nodes: int
    tight_bb_nodes: int
    assigned_base: dict[str, str]
    open_bases: tuple[str, ...]


@dataclass(frozen=True)
class MaintTask:
    task_id: str
    duration_hours: int


@dataclass(frozen=True)
class CrewShiftData:
    num_teams: int
    regular_hours_cap: int
    max_overtime_hours: int
    team_fixed_cost: float
    overtime_cost_per_hour: float
    tasks: tuple[MaintTask, ...]


@dataclass(frozen=True)
class CrewShiftResult:
    status: str
    total_cost: float
    team_tasks: tuple[tuple[str, ...], ...]
    team_hours: tuple[int, ...]
    team_overtime: tuple[int, ...]
    active_teams: int
    bb_nodes: int


def _build_base_costs() -> dict[tuple[str, str], float]:
    costs: dict[tuple[str, str], float] = {}
    for a in ("A1", "A2", "A3"):
        for b in ("B_JFK", "B_ORD", "B_DFW", "B_ATL"):
            costs[a, b] = 200.0 if b == "B_JFK" else 1400.0
    for a in ("A4", "A5"):
        for b in ("B_JFK", "B_ORD", "B_DFW", "B_ATL"):
            costs[a, b] = 200.0 if b == "B_ORD" else 1400.0
    costs["A6", "B_DFW"] = 200.0
    costs["A6", "B_JFK"] = 1600.0
    costs["A6", "B_ORD"] = 1600.0
    costs["A6", "B_ATL"] = 1800.0
    return costs


DEFAULT_BASE_DATA = MaintenanceBaseData(
    aircraft=("A1", "A2", "A3", "A4", "A5", "A6"),
    bases=("B_JFK", "B_ORD", "B_DFW", "B_ATL"),
    base_fixed_costs={"B_JFK": 4000.0, "B_ORD": 4500.0, "B_DFW": 4200.0, "B_ATL": 5000.0},
    max_aircraft_per_base=4,
    assignment_costs=_build_base_costs(),
)

_TASKS = (
    MaintTask("T1", 5),
    MaintTask("T2", 4),
    MaintTask("T3", 4),
    MaintTask("T4", 3),
    MaintTask("T5", 3),
    MaintTask("T6", 2),
    MaintTask("T7", 2),
)

DEFAULT_CREW_DATA = CrewShiftData(
    num_teams=4,
    regular_hours_cap=7,
    max_overtime_hours=2,
    team_fixed_cost=1000.0,
    overtime_cost_per_hour=250.0,
    tasks=_TASKS,
)

NO_OVERTIME_CREW_DATA = CrewShiftData(
    num_teams=4,
    regular_hours_cap=8,
    max_overtime_hours=2,
    team_fixed_cost=1000.0,
    overtime_cost_per_hour=250.0,
    tasks=_TASKS,
)
