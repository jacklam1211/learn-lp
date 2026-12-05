"""Module 03 Exercise: Min-Cost Aircraft Ferry Flow with PySCIPOpt."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m03_network_flow.data import FerryFlowResult, FerryNetworkData


def solve_ferry_flow(data: FerryNetworkData) -> FerryFlowResult:
    """Solve the empty aircraft ferrying minimum-cost flow LP using PySCIPOpt.

    TODO:
    1. Create a PySCIPOpt Model and call model.hideOutput().
    2. Create one continuous flow variable (vtype="C") in [0, arc.capacity]
       for each arc in data.arcs.
    3. For every airport in data.airports, enforce flow conservation with model.addCons:
       outflow - inflow == data.net_supply[airport].
    4. Minimize quicksum(arc.cost_per_aircraft * flows[(arc.origin, arc.dest)]).
    5. Return FerryFlowResult(status="OPTIMAL", flows=..., total_cost=...).
    """
    raise NotImplementedError("Implement solve_ferry_flow in modules/m03_network_flow/exercise.py")
