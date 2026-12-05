"""Module 06 Exercise: Schedule Retiming, Tail Swaps & Restrictions with PySCIPOpt."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m06_schedule_retiming.data import AssignedLeg, RetimingData, RetimingResult


def solve_schedule_retiming(data: RetimingData) -> RetimingResult:
    """Optimize an existing baseline schedule using retiming copies, tail swaps, and cancellations.

    TODO:
    1. Create a PySCIPOpt Model and call model.hideOutput().
    2. Compute baseline_cost = sum(data.operating_costs[f.base_tail, f.flight_id] for f in data.flights).
    3. Build valid flight-time copies (fid, shift) that do NOT depart or arrive inside data.curfews
       (curfew [start, end) forbids any event time t with start <= t < end).
    4. For each tail t, create binary variables (vtype="B"):
       - start[t, fid, shift] (only if origin == t.start_airport and (t, fid) not forbidden)
       - conn[t, (fid1, s1), (fid2, s2)] (if dest1 == orig2, turnaround satisfied, neither forbidden)
       - end[t, fid, shift]
       and cancel[fid] binary variable for each flight.
    5. Enforce with model.addCons and quicksum:
       - Coverage with cancel: quicksum(incoming over all tails and shifts) + cancel[fid] == 1
       - Per-tail flow conservation at every valid (fid, shift) copy
       - At most 1 start per tail
    6. Minimize operating cost + shift penalty + swap penalty (if tail != f.base_tail) + cancel penalty.
    7. Return RetimingResult.
    """
    raise NotImplementedError("Implement solve_schedule_retiming in modules/m06_schedule_retiming/exercise.py")
