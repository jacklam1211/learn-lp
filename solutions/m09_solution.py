"""Reference solution for Module 09: MIP Theory, LP Relaxations & Symmetry Breaking."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m09_mip_theory_and_tuning.data import (
    CrewShiftData,
    CrewShiftResult,
    MaintenanceBaseData,
    RelaxationComparisonResult,
)


def _solve_base_model(
    data: MaintenanceBaseData,
    linear_relaxation: bool,
    disaggregated: bool,
) -> tuple[str, float, int, dict[str, str], tuple[str, ...]]:
    solver = pywraplp.Solver.CreateSolver("GLOP" if linear_relaxation else "SCIP")
    if solver is None:
        raise RuntimeError("Solver unavailable.")

    def mk_var(name: str):
        return solver.NumVar(0.0, 1.0, name) if linear_relaxation else solver.BoolVar(name)

    x = {(a, b): mk_var(f"x_{a}_{b}") for a in data.aircraft for b in data.bases}
    y = {b: mk_var(f"y_{b}") for b in data.bases}

    for a in data.aircraft:
        solver.Add(solver.Sum(x[a, b] for b in data.bases) == 1, f"cover_{a}")

    for b in data.bases:
        solver.Add(
            solver.Sum(x[a, b] for a in data.aircraft) <= data.max_aircraft_per_base * y[b],
            f"cap_{b}",
        )
        if disaggregated:
            for a in data.aircraft:
                solver.Add(x[a, b] <= y[b], f"tight_{a}_{b}")

    solver.Minimize(
        solver.Sum(data.base_fixed_costs[b] * y[b] for b in data.bases)
        + solver.Sum(data.assignment_costs[a, b] * x[a, b] for a in data.aircraft for b in data.bases)
    )
    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return "INFEASIBLE", 0.0, 0, {}, ()

    nodes = 0 if linear_relaxation else int(solver.nodes())
    if linear_relaxation:
        return "OPTIMAL", solver.Objective().Value(), nodes, {}, ()

    assigned = {
        a: next(b for b in data.bases if x[a, b].solution_value() > 0.5)
        for a in data.aircraft
    }
    open_bases = tuple(b for b in data.bases if y[b].solution_value() > 0.5)
    return "OPTIMAL", solver.Objective().Value(), nodes, assigned, open_bases


def compare_relaxation_tightness(data: MaintenanceBaseData) -> RelaxationComparisonResult:
    _, weak_lp, _, _, _ = _solve_base_model(data, linear_relaxation=True, disaggregated=False)
    _, tight_lp, _, _, _ = _solve_base_model(data, linear_relaxation=True, disaggregated=True)
    st_w, weak_obj, weak_nodes, _, _ = _solve_base_model(data, linear_relaxation=False, disaggregated=False)
    st_t, tight_obj, tight_nodes, assigned, open_bases = _solve_base_model(
        data, linear_relaxation=False, disaggregated=True
    )

    if st_w != "OPTIMAL" or st_t != "OPTIMAL":
        return RelaxationComparisonResult("INFEASIBLE", 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0, {}, ())

    weak_gap = 100.0 * (weak_obj - weak_lp) / max(1.0, abs(weak_obj))
    tight_gap = 100.0 * (tight_obj - tight_lp) / max(1.0, abs(tight_obj))
    return RelaxationComparisonResult(
        status="OPTIMAL",
        milp_optimal_cost=tight_obj,
        weak_lp_bound=weak_lp,
        tight_lp_bound=tight_lp,
        weak_gap_pct=weak_gap,
        tight_gap_pct=tight_gap,
        weak_bb_nodes=weak_nodes,
        tight_bb_nodes=tight_nodes,
        assigned_base=assigned,
        open_bases=open_bases,
    )


def solve_crew_shift_allocation(data: CrewShiftData, break_symmetry: bool = True) -> CrewShiftResult:
    solver = pywraplp.Solver.CreateSolver("SCIP")
    if solver is None:
        raise RuntimeError("SCIP solver unavailable.")

    teams = range(data.num_teams)
    active = {k: solver.BoolVar(f"active_{k}") for k in teams}
    overtime = {k: solver.IntVar(0, data.max_overtime_hours, f"ot_{k}") for k in teams}
    assign = {
        (t.task_id, k): solver.BoolVar(f"assign_{t.task_id}_{k}")
        for t in data.tasks
        for k in teams
    }

    for t in data.tasks:
        solver.Add(solver.Sum(assign[t.task_id, k] for k in teams) == 1, f"cover_{t.task_id}")

    workloads = {
        k: solver.Sum(t.duration_hours * assign[t.task_id, k] for t in data.tasks)
        for k in teams
    }

    for k in teams:
        solver.Add(
            workloads[k] <= data.regular_hours_cap * active[k] + overtime[k],
            f"cap_{k}",
        )
        solver.Add(overtime[k] <= data.max_overtime_hours * active[k], f"ot_link_{k}")

    if break_symmetry:
        for k in range(data.num_teams - 1):
            solver.Add(active[k] >= active[k + 1], f"sym_act_{k}")
            solver.Add(workloads[k] >= workloads[k + 1], f"sym_load_{k}")

    solver.Minimize(
        solver.Sum(
            data.team_fixed_cost * active[k] + data.overtime_cost_per_hour * overtime[k]
            for k in teams
        )
    )

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return CrewShiftResult("INFEASIBLE", 0.0, (), (), (), 0, 0)

    team_tasks = tuple(
        tuple(t.task_id for t in data.tasks if assign[t.task_id, k].solution_value() > 0.5)
        for k in teams
    )
    dur_map = {t.task_id: t.duration_hours for t in data.tasks}
    team_hours = tuple(sum(dur_map[tid] for tid in grp) for grp in team_tasks)
    team_ot = tuple(int(round(overtime[k].solution_value())) for k in teams)
    active_count = sum(1 for k in teams if active[k].solution_value() > 0.5)
    return CrewShiftResult(
        status="OPTIMAL",
        total_cost=solver.Objective().Value(),
        team_tasks=team_tasks,
        team_hours=team_hours,
        team_overtime=team_ot,
        active_teams=active_count,
        bb_nodes=int(solver.nodes()),
    )
