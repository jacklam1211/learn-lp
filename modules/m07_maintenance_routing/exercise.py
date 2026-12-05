"""Module 07 Exercise: Maintenance Routing with Big-M Flight-Hour Reset & Hangar Capacity."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m07_maintenance_routing.data import MaintenanceCheck, MaintenanceData, MaintenanceResult


def solve_maintenance_routing(data: MaintenanceData) -> MaintenanceResult:
    """Solve 2-day tail assignment + maintenance scheduling MILP using PySCIPOpt.

    TODO:
    1. Create a PySCIPOpt Model and call model.hideOutput().
    2. Build connection network (start, conn, end) respecting origin, dest, and min_turnaround_min.
    3. Identify eligible maintenance connections (i, j) where i.dest in data.maint_bases
       and j.dep_min - i.arr_min >= data.min_turnaround_min + data.maint_duration_min.
       Create m[t, i, j] binary variable linked via m[t, i, j] <= conn[t, i, j].
    4. Create continuous cum_hours[t, f] (vtype="C") in [0, data.max_hours_between_checks]:
       - Start bound: cum_hours[t, f] >= (t.init_hours + f.block_hours) * start[t, f]
       - Forbid start[t, f] if t.init_hours + f.block_hours > data.max_hours_between_checks
       - Connection Big-M reset:
         cum_hours[t, j] >= cum_hours[t, i] + j.block_hours
                            - (H_max + j.block_hours) * (1 - conn[t, i, j])
                            - H_max * m[t, i, j]
         cum_hours[t, j] >= j.block_hours * conn[t, i, j]
    5. Enforce hangar capacity at each base b and maintenance start time tau = i.arr_min:
       quicksum(m[t, i', j'] for base b with i'.arr_min <= tau < i'.arr_min + data.maint_duration_min) <= cap[b].
    6. Minimize operating costs + data.maint_cost * quicksum(m).
    7. Return MaintenanceResult.
    """
    raise NotImplementedError("Implement solve_maintenance_routing in modules/m07_maintenance_routing/exercise.py")
