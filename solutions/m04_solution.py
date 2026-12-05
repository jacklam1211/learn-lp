"""Reference solution for Module 04: Fleet Assignment & Hangar Opening."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m04_milp_linearization.data import FleetHangarData, FleetHangarResult


def solve_fleet_and_hangar(data: FleetHangarData) -> FleetHangarResult:
    model = Model("fleet_and_hangar")
    model.hideOutput()

    x = {
        (f.flight_id, k): model.addVar(f"x_{f.flight_id}_{k}", vtype="B")
        for f in data.flights
        for k in data.fleets
    }
    y = {h: model.addVar(f"y_{h}", vtype="B") for h in data.hangar_airports}

    for f in data.flights:
        model.addCons(quicksum(x[f.flight_id, k] for k in data.fleets) == 1, name=f"cover_{f.flight_id}")

    for k in data.fleets:
        model.addCons(
            quicksum(x[f.flight_id, k] for f in data.flights) <= data.fleet_max_flights[k],
            name=f"fleet_cap_{k}",
        )

    for fid, k in data.forbidden_pairs:
        model.addCons(x[fid, k] == 0, name=f"forbid_{fid}_{k}")

    for h in data.hangar_airports:
        arriving = [f for f in data.flights if f.dest == h]
        big_m = len(arriving)
        if big_m > 0:
            model.addCons(
                quicksum(x[f.flight_id, data.hangar_required_fleet] for f in arriving) <= big_m * y[h],
                name=f"hangar_{h}",
            )
        else:
            model.addCons(y[h] == 0, name=f"hangar_unused_{h}")

    op_expr = quicksum(
        data.operating_costs[f.flight_id, k] * x[f.flight_id, k]
        for f in data.flights
        for k in data.fleets
    )
    hangar_expr = quicksum(data.hangar_fixed_costs[h] * y[h] for h in data.hangar_airports)
    model.setObjective(op_expr + hangar_expr, "minimize")

    model.optimize()
    if model.getStatus() != "optimal":
        return FleetHangarResult("INFEASIBLE", {}, (), 0.0, 0.0, 0.0)

    assigned = {
        f.flight_id: next(k for k in data.fleets if model.getVal(x[f.flight_id, k]) > 0.5)
        for f in data.flights
    }
    open_hangars = tuple(h for h in data.hangar_airports if model.getVal(y[h]) > 0.5)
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
