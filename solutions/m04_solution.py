"""Reference solution for Module 04: Fleet Assignment & Hangar Opening."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m04_milp_linearization.data import FleetHangarData, FleetHangarResult


def solve_fleet_and_hangar(data: FleetHangarData) -> FleetHangarResult:
    solver = pywraplp.Solver.CreateSolver("SCIP")
    if solver is None:
        raise RuntimeError("SCIP solver unavailable.")

    x = {
        (f.flight_id, k): solver.BoolVar(f"x_{f.flight_id}_{k}")
        for f in data.flights
        for k in data.fleets
    }
    y = {h: solver.BoolVar(f"y_{h}") for h in data.hangar_airports}

    for f in data.flights:
        solver.Add(solver.Sum(x[f.flight_id, k] for k in data.fleets) == 1, f"cover_{f.flight_id}")

    for k in data.fleets:
        solver.Add(
            solver.Sum(x[f.flight_id, k] for f in data.flights) <= data.fleet_max_flights[k],
            f"fleet_cap_{k}",
        )

    for fid, k in data.forbidden_pairs:
        solver.Add(x[fid, k] == 0, f"forbid_{fid}_{k}")

    for h in data.hangar_airports:
        arriving = [f for f in data.flights if f.dest == h]
        big_m = len(arriving)
        if big_m > 0:
            solver.Add(
                solver.Sum(x[f.flight_id, data.hangar_required_fleet] for f in arriving) <= big_m * y[h],
                f"hangar_{h}",
            )
        else:
            solver.Add(y[h] == 0, f"hangar_unused_{h}")

    op_expr = solver.Sum(
        data.operating_costs[f.flight_id, k] * x[f.flight_id, k]
        for f in data.flights
        for k in data.fleets
    )
    hangar_expr = solver.Sum(data.hangar_fixed_costs[h] * y[h] for h in data.hangar_airports)
    solver.Minimize(op_expr + hangar_expr)

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return FleetHangarResult("INFEASIBLE", {}, (), 0.0, 0.0, 0.0)

    assigned = {
        f.flight_id: next(k for k in data.fleets if x[f.flight_id, k].solution_value() > 0.5)
        for f in data.flights
    }
    open_hangars = tuple(h for h in data.hangar_airports if y[h].solution_value() > 0.5)
    op_cost = sum(data.operating_costs[fid, k] for fid, k in assigned.items())
    h_cost = sum(data.hangar_fixed_costs[h] for h in open_hangars)
    return FleetHangarResult(
        status="OPTIMAL",
        assigned_fleet=assigned,
        open_hangars=open_hangars,
        operating_cost=op_cost,
        hangar_cost=h_cost,
        total_cost=op_cost + h_cost,
    )
