"""Module 09 Exercise: LP Relaxation Tightness, IntVar & Symmetry Breaking."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m09_mip_theory_and_tuning.data import (
    CrewShiftData,
    CrewShiftResult,
    MaintenanceBaseData,
    RelaxationComparisonResult,
)


def compare_relaxation_tightness(data: MaintenanceBaseData) -> RelaxationComparisonResult:
    """Compare weak aggregated Big-M vs tight disaggregated linking in LP & MILP.

    TODO:
    1. Build a helper that creates the facility-location aircraft-to-base model with two flags:
       - linear_relaxation: True -> use GLOP and continuous [0, 1] NumVars; False -> use SCIP and BoolVars
       - disaggregated: False -> only sum_a x[a, b] <= max_cap * y[b]
                        True  -> also add x[a, b] <= y[b] for every (a, b)
    2. Solve all 4 variants:
       - weak_lp, tight_lp (GLOP)
       - weak_milp, tight_milp (SCIP; read solver.nodes() for node counts)
    3. Compute integrality gaps: 100.0 * (milp_opt - lp_bound) / milp_opt.
    4. Return RelaxationComparisonResult using the tight MILP assignment.
    """
    raise NotImplementedError(
        "Implement compare_relaxation_tightness in modules/m09_mip_theory_and_tuning/exercise.py"
    )


def solve_crew_shift_allocation(data: CrewShiftData, break_symmetry: bool = True) -> CrewShiftResult:
    """Assign maintenance tasks to identical teams with integer overtime & symmetry breaking.

    TODO:
    1. Create a SCIP solver.
    2. Variables per team k in range(data.num_teams):
       - active[k] BoolVar
       - overtime[k] IntVar in [0, data.max_overtime_hours]
       - assign[t.task_id, k] BoolVar for each task t
    3. Constraints:
       - Each task assigned to exactly 1 team
       - Team workload <= data.regular_hours_cap * active[k] + overtime[k]
       - Overtime linking: overtime[k] <= data.max_overtime_hours * active[k]
       - If break_symmetry is True:
         active[k] >= active[k + 1] and workload(k) >= workload(k + 1) for k < num_teams - 1
    4. Minimize sum(team_fixed_cost * active[k] + overtime_cost_per_hour * overtime[k]).
    5. Return CrewShiftResult with solver.nodes() as bb_nodes.
    """
    raise NotImplementedError(
        "Implement solve_crew_shift_allocation in modules/m09_mip_theory_and_tuning/exercise.py"
    )
