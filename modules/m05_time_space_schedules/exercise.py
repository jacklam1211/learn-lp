"""Module 05 Exercise: Tail Assignment Connection Network with SCIP."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m05_time_space_schedules.data import TailScheduleData, TailScheduleResult


def solve_tail_assignment(data: TailScheduleData) -> TailScheduleResult:
    """Assign every scheduled flight to a tail respecting spatial continuity & turnaround.

    TODO:
    1. Create a SCIP solver.
    2. Build feasible connections (i, j) where i.dest == j.origin and
       j.dep_min >= i.arr_min + data.min_turnaround_min.
    3. For each tail t:
       - start[t, f] BoolVar for flights f with f.origin == t.start_airport
       - conn[t, i, j] BoolVar for feasible connections (i, j)
       - end[t, f] BoolVar for each flight f
    4. Enforce:
       - Exact coverage of every flight f across all tails (incoming start + conn == 1)
       - Flow conservation per tail t and flight f: incoming == outgoing (conn + end)
       - At most 1 start per tail t
    5. Minimize total operating cost and reconstruct ordered tail_routes & flight_to_tail.
    """
    raise NotImplementedError("Implement solve_tail_assignment in modules/m05_time_space_schedules/exercise.py")
