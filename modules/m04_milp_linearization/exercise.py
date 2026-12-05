"""Module 04 Exercise: Fleet Assignment, Curfews & Hangar Fixed Costs with PySCIPOpt."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m04_milp_linearization.data import FleetHangarData, FleetHangarResult


def solve_fleet_and_hangar(data: FleetHangarData) -> FleetHangarResult:
    """Solve fleet assignment + Big-M hangar opening MILP using PySCIPOpt.

    TODO:
    1. Create a PySCIPOpt Model and call model.hideOutput().
    2. Binary variables (vtype="B"):
       - x[f.flight_id, k] for each flight f and fleet k
       - y[h] for each hangar airport h in data.hangar_airports
    3. Constraints (model.addCons):
       - Exact flight coverage: quicksum_k x[f, k] == 1 for each flight f
       - Fleet capacity: quicksum_f x[f, k] <= data.fleet_max_flights[k] for each fleet k
       - Forbidden pairs: x[f, k] == 0 for each (f, k) in data.forbidden_pairs
       - Tight Big-M hangar linking: for each h in data.hangar_airports,
         quicksum(x[f.flight_id, data.hangar_required_fleet] for f with f.dest == h) <= M_h * y[h]
         where M_h = count of flights landing at h.
    4. Minimize operating cost + hangar fixed cost and return FleetHangarResult.
    """
    raise NotImplementedError("Implement solve_fleet_and_hangar in modules/m04_milp_linearization/exercise.py")
