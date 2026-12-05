"""Reference solution for Module 03: Min-Cost Aircraft Ferry Flow."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m03_network_flow.data import FerryFlowResult, FerryNetworkData


def solve_ferry_flow(data: FerryNetworkData) -> FerryFlowResult:
    model = Model("ferry_flow")
    model.hideOutput()

    flows = {
        (arc.origin, arc.dest): model.addVar(
            f"f_{arc.origin}_{arc.dest}", vtype="C", lb=0.0, ub=arc.capacity
        )
        for arc in data.arcs
    }

    for airport in data.airports:
        outflow = quicksum(flows[(a.origin, a.dest)] for a in data.arcs if a.origin == airport)
        inflow = quicksum(flows[(a.origin, a.dest)] for a in data.arcs if a.dest == airport)
        model.addCons(outflow - inflow == data.net_supply[airport], name=f"balance_{airport}")

    model.setObjective(
        quicksum(arc.cost_per_aircraft * flows[(arc.origin, arc.dest)] for arc in data.arcs),
        "minimize",
    )

    model.optimize()
    if model.getStatus() != "optimal":
        return FerryFlowResult(status="INFEASIBLE", flows={}, total_cost=0.0)

    return FerryFlowResult(
        status="OPTIMAL",
        flows={k: model.getVal(v) for k, v in flows.items()},
        total_cost=model.getObjVal(),
    )
