"""Module 02 Exercise: Soft Constraints, Slack Variables & Shadow Prices."""

from __future__ import annotations

from pyscipopt import Model, SCIP_PARAMSETTING, quicksum

from modules.m02_sensitivity_soft_constraints.data import SlotData, SlotResult


def solve_slot_allocation(data: SlotData) -> SlotResult:
    """Solve hub runway slot allocation LP with shortfall penalties and extract duals.

    TODO:
    1. Create a PySCIPOpt Model and turn off presolve/heuristics/propagation so LP duals
       are preserved:
         model.setPresolve(SCIP_PARAMSETTING.OFF)
         model.setHeuristics(SCIP_PARAMSETTING.OFF)
         model.disablePropagation()
    2. For each bank b in data.banks, create continuous variables (ub=None for +inf):
       - allocated[b] >= 0
       - shortfall[b] >= 0
    3. Add demand balance constraint: allocated[b] + shortfall[b] == data.demand[b]
    4. Add bank slot capacity constraints (save references!): allocated[b] <= data.slot_capacity[b]
    5. Add global cap constraint (save reference!): quicksum(allocated[b]) <= data.max_total_flights
    6. Minimize quicksum(operating_cost[b] * allocated[b] + shortfall_penalty[b] * shortfall[b]).
    7. After optimizing, extract model.getDualSolVal(c) for shadow prices and
       model.getVarRedcost(shortfall[b]) for reduced costs.
    """
    raise NotImplementedError("Implement solve_slot_allocation in modules/m02_sensitivity_soft_constraints/exercise.py")
