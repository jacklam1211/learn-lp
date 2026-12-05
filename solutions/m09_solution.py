"""Reference solution for Module 09: MIP Theory, LP Relaxations & Symmetry Breaking."""

from __future__ import annotations

from pyscipopt import Model, quicksum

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
    model = Model("base_location")
    model.hideOutput()

    vtype = "C" if linear_relaxation else "B"
    x = {(a, b): model.addVar(f"x_{a}_{b}", vtype=vtype, lb=0.0, ub=1.0) for a in data.aircraft for b in data.bases}
    y = {b: model.addVar(f"y_{b}", vtype=vtype, lb=0.0, ub=1.0) for b in data.bases}

    for a in data.aircraft:
        model.addCons(quicksum(x[a, b] for b in data.bases) == 1, name=f"cover_{a}")

    for b in data.bases:
        model.addCons(
            quicksum(x[a, b] for a in data.aircraft) <= data.max_aircraft_per_base * y[b],
            name=f"cap_{b}",
        )
        if disaggregated:
            for a in data.aircraft:
                model.addCons(x[a, b] <= y[b], name=f"tight_{a}_{b}")

    model.setObjective(
        quicksum(data.base_fixed_costs[b] * y[b] for b in data.bases)
        + quicksum(data.assignment_costs[a, b] * x[a, b] for a in data.aircraft for b in data.bases),
        "minimize",
    )
    model.optimize()
    if model.getStatus() != "optimal":
        return "INFEASIBLE", 0.0, 0, {}, ()

    nodes = 0 if linear_relaxation else int(model.getNNodes())
    if linear_relaxation:
        return "OPTIMAL", model.getObjVal(), nodes, {}, ()

    assigned = {
        a: next(b for b in data.bases if model.getVal(x[a, b]) > 0.5)
        for a in data.aircraft
    }
    open_bases = tuple(b for b in data.bases if model.getVal(y[b]) > 0.5)
    return "OPTIMAL", model.getObjVal(), nodes, assigned, open_bases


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
    model = Model("crew_shift")
    model.hideOutput()

    teams = range(data.num_teams)
    active = {k: model.addVar(f"active_{k}", vtype="B") for k in teams}
    overtime = {k: model.addVar(f"ot_{k}", vtype="I", lb=0, ub=data.max_overtime_hours) for k in teams}
    assign = {
        (t.task_id, k): model.addVar(f"assign_{t.task_id}_{k}", vtype="B")
        for t in data.tasks
        for k in teams
    }

    for t in data.tasks:
        model.addCons(quicksum(assign[t.task_id, k] for k in teams) == 1, name=f"cover_{t.task_id}")

    workloads = {
        k: quicksum(t.duration_hours * assign[t.task_id, k] for t in data.tasks)
        for k in teams
    }

    for k in teams:
        model.addCons(
            workloads[k] <= data.regular_hours_cap * active[k] + overtime[k],
            name=f"cap_{k}",
        )
        model.addCons(overtime[k] <= data.max_overtime_hours * active[k], name=f"ot_link_{k}")

    if break_symmetry:
        for k in range(data.num_teams - 1):
            model.addCons(active[k] >= active[k + 1], name=f"sym_act_{k}")
            model.addCons(workloads[k] >= workloads[k + 1], name=f"sym_load_{k}")

    model.setObjective(
        quicksum(
            data.team_fixed_cost * active[k] + data.overtime_cost_per_hour * overtime[k]
            for k in teams
        ),
        "minimize",
    )

    model.optimize()
    if model.getStatus() != "optimal":
        return CrewShiftResult("INFEASIBLE", 0.0, (), (), (), 0, 0)

    team_tasks = tuple(
        tuple(t.task_id for t in data.tasks if model.getVal(assign[t.task_id, k]) > 0.5)
        for k in teams
    )
    dur_map = {t.task_id: t.duration_hours for t in data.tasks}
    team_hours = tuple(sum(dur_map[tid] for tid in grp) for grp in team_tasks)
    team_ot = tuple(int(round(model.getVal(overtime[k]))) for k in teams)
    active_count = sum(1 for k in teams if model.getVal(active[k]) > 0.5)
    return CrewShiftResult(
        status="OPTIMAL",
        total_cost=model.getObjVal(),
        team_tasks=team_tasks,
        team_hours=team_hours,
        team_overtime=team_ot,
        active_teams=active_count,
        bb_nodes=int(model.getNNodes()),
    )
