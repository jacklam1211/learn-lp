"""Reference solution for Module 03: Min-Cost Aircraft Ferry Flow."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m03_network_flow.data import FerryFlowResult, FerryNetworkData


def solve_ferry_flow(data: FerryNetworkData) -> FerryFlowResult:
    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("GLOP solver unavailable.")

    flows = {
        (arc.origin, arc.dest): solver.NumVar(0.0, arc.capacity, f"f_{arc.origin}_{arc.dest}")
        for arc in data.arcs
    }

    for airport in data.airports:
        outflow = solver.Sum(flows[(a.origin, a.dest)] for a in data.arcs if a.origin == airport)
        inflow = solver.Sum(flows[(a.origin, a.dest)] for a in data.arcs if a.dest == airport)
        solver.Add(outflow - inflow == data.net_supply[airport], f"balance_{airport}")

    solver.Minimize(
        solver.Sum(arc.cost_per_aircraft * flows[(arc.origin, arc.dest)] for arc in data.arcs)
    )

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return FerryFlowResult(status="INFEASIBLE", flows={}, total_cost=0.0)

    return FerryFlowResult(
        status="OPTIMAL",
        flows={k: v.solution_value() for k, v in flows.items()},
        total_cost=solver.Objective().Value(),
    )
