"""Module 03 Exercise: Min-Cost Aircraft Ferry Flow with OR-Tools GLOP."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m03_network_flow.data import FerryFlowResult, FerryNetworkData


def solve_ferry_flow(data: FerryNetworkData) -> FerryFlowResult:
    """Solve the empty aircraft ferrying minimum-cost flow LP using GLOP.

    TODO:
    1. Create GLOP solver.
    2. Create one continuous flow variable f[(arc.origin, arc.dest)] in [0, arc.capacity]
       for each arc in data.arcs.
    3. For every airport in data.airports, enforce flow conservation:
       outflow - inflow == data.net_supply[airport].
    4. Minimize total ferry cost sum(arc.cost_per_aircraft * f[(arc.origin, arc.dest)]).
    5. Return FerryFlowResult(status="OPTIMAL", flows=..., total_cost=...).
    """
    raise NotImplementedError("Implement solve_ferry_flow in modules/m03_network_flow/exercise.py")
