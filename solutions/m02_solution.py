"""Reference solution for Module 02: Hub Runway Slot Allocation LP."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m02_sensitivity_soft_constraints.data import SlotData, SlotResult


def solve_slot_allocation(data: SlotData) -> SlotResult:
    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("GLOP solver unavailable.")

    inf = solver.infinity()
    allocated = {b: solver.NumVar(0.0, inf, f"alloc_{b}") for b in data.banks}
    shortfall = {b: solver.NumVar(0.0, inf, f"short_{b}") for b in data.banks}

    slot_constrs = {}
    for b in data.banks:
        solver.Add(allocated[b] + shortfall[b] == data.demand[b], f"demand_{b}")
        slot_constrs[b] = solver.Add(allocated[b] <= data.slot_capacity[b], f"cap_{b}")

    global_constr = solver.Add(
        solver.Sum(allocated[b] for b in data.banks) <= data.max_total_flights,
        "global_cap",
    )

    solver.Minimize(
        solver.Sum(
            data.operating_cost[b] * allocated[b] + data.shortfall_penalty[b] * shortfall[b]
            for b in data.banks
        )
    )

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return SlotResult(
            status="INFEASIBLE",
            allocated={},
            shortfall={},
            total_cost=0.0,
            slot_shadow_prices={},
            global_cap_shadow_price=0.0,
            shortfall_reduced_costs={},
        )

    return SlotResult(
        status="OPTIMAL",
        allocated={b: allocated[b].solution_value() for b in data.banks},
        shortfall={b: shortfall[b].solution_value() for b in data.banks},
        total_cost=solver.Objective().Value(),
        slot_shadow_prices={b: slot_constrs[b].DualValue() for b in data.banks},
        global_cap_shadow_price=global_constr.DualValue(),
        shortfall_reduced_costs={b: shortfall[b].ReducedCost() for b in data.banks},
    )
