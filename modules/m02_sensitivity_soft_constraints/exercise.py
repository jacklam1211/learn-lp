"""Module 02 Exercise: Soft Constraints, Slack Variables & Shadow Prices."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m02_sensitivity_soft_constraints.data import SlotData, SlotResult


def solve_slot_allocation(data: SlotData) -> SlotResult:
    """Solve hub runway slot allocation LP with shortfall penalties and extract duals.

    TODO:
    1. Create GLOP solver.
    2. For each bank b in data.banks, create continuous variables:
       - allocated[b] >= 0
       - shortfall[b] >= 0
    3. Add demand balance constraint: allocated[b] + shortfall[b] == data.demand[b]
    4. Add bank slot capacity constraints (save references!): allocated[b] <= data.slot_capacity[b]
    5. Add global cap constraint (save reference!): sum(allocated[b]) <= data.max_total_flights
    6. Minimize sum(operating_cost[b] * allocated[b] + shortfall_penalty[b] * shortfall[b]).
    7. After solving, extract DualValue() on each slot capacity constraint and the global cap,
       plus ReducedCost() on each shortfall variable.
    """
    raise NotImplementedError("Implement solve_slot_allocation in modules/m02_sensitivity_soft_constraints/exercise.py")
