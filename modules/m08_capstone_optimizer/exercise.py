"""Module 08 Exercise: Integrated Flight & Maintenance Schedule Optimizer."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m08_capstone_optimizer.data import (
    CapstoneAssignedLeg,
    CapstoneData,
    CapstoneMaintCheck,
    CapstoneResult,
    InfeasibilityReport,
)


def solve_integrated_schedule(data: CapstoneData, time_limit_ms: int = 10_000) -> CapstoneResult:
    """Optimize the integrated 2-day flight & maintenance schedule using SCIP.

    TODO:
    Combine Modules 05, 06, and 07:
    1. Build curfew-valid flight copies (fid, shift) and feasible connections (turnaround + compatibility).
    2. Build connection DAG variables (start, conn, end), cancellation variables, maintenance
       check variables m[tid, c1, c2], and continuous cum_hours[tid, fid, shift].
    3. Enforce:
       - Flight coverage + cancellation == 1
       - Per-tail flow conservation & <= 1 start
       - Initial & connection cumulative flight hours with Big-M maintenance reset
       - Hangar bay concurrency capacity at every maintenance base & check start time
    4. Set solver.SetTimeLimit(time_limit_ms), minimize total cost (operating + shift + swap + maint + cancel),
       compute MIP gap from BestBound(), and return CapstoneResult.
    """
    raise NotImplementedError("Implement solve_integrated_schedule in modules/m08_capstone_optimizer/exercise.py")


def diagnose_infeasible_schedule(data: CapstoneData) -> InfeasibilityReport:
    """Use elastic relaxation variables (like Gurobi feasRelaxS) to pinpoint conflicting rules.

    TODO:
    1. Check if solve_integrated_schedule(data) is already feasible; if OPTIMAL and no
       cancellations, return InfeasibilityReport(True, (), (), ()).
    2. Otherwise build an elastic MILP with non-negative slack variables on max_hours_between_checks
       and hangar_capacity (plus cancel[fid]) heavily penalized, solve, and return which flights/tails/bases
       required relaxation.
    """
    raise NotImplementedError("Implement diagnose_infeasible_schedule in modules/m08_capstone_optimizer/exercise.py")
