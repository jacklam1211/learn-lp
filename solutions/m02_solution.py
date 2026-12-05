"""Reference solution for Module 02: Hub Runway Slot Allocation LP."""

from __future__ import annotations

from pyscipopt import Model, SCIP_PARAMSETTING, quicksum

from modules.m02_sensitivity_soft_constraints.data import SlotData, SlotResult


def solve_slot_allocation(data: SlotData) -> SlotResult:
    model = Model("slot_allocation")
    model.hideOutput()
    # Disable presolve, heuristics, and propagation so LP duals and reduced costs stay intact
    model.setPresolve(SCIP_PARAMSETTING.OFF)
    model.setHeuristics(SCIP_PARAMSETTING.OFF)
    model.disablePropagation()

    allocated = {b: model.addVar(f"alloc_{b}", vtype="C", lb=0.0, ub=None) for b in data.banks}
    shortfall = {b: model.addVar(f"short_{b}", vtype="C", lb=0.0, ub=None) for b in data.banks}

    slot_constrs = {}
    for b in data.banks:
        model.addCons(allocated[b] + shortfall[b] == data.demand[b], name=f"demand_{b}")
        slot_constrs[b] = model.addCons(allocated[b] <= data.slot_capacity[b], name=f"cap_{b}")

    global_constr = model.addCons(
        quicksum(allocated[b] for b in data.banks) <= data.max_total_flights,
        name="global_cap",
    )

    model.setObjective(
        quicksum(
            data.operating_cost[b] * allocated[b] + data.shortfall_penalty[b] * shortfall[b]
            for b in data.banks
        ),
        "minimize",
    )

    model.optimize()
    if model.getStatus() != "optimal":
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
        allocated={b: model.getVal(allocated[b]) for b in data.banks},
        shortfall={b: model.getVal(shortfall[b]) for b in data.banks},
        total_cost=model.getObjVal(),
        slot_shadow_prices={b: model.getDualSolVal(slot_constrs[b]) for b in data.banks},
        global_cap_shadow_price=model.getDualSolVal(global_constr),
        shortfall_reduced_costs={b: model.getVarRedcost(shortfall[b]) for b in data.banks},
    )
