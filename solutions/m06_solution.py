"""Reference solution for Module 06: Schedule Retiming & Tail Swaps."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m06_schedule_retiming.data import AssignedLeg, RetimingData, RetimingResult


def _in_curfew(airport: str, t_min: int, curfews: dict[str, tuple[int, int]]) -> bool:
    if airport not in curfews:
        return False
    start, end = curfews[airport]
    return start <= t_min < end


def solve_schedule_retiming(data: RetimingData) -> RetimingResult:
    model = Model("schedule_retiming")
    model.hideOutput()

    baseline_cost = sum(data.operating_costs[f.base_tail, f.flight_id] for f in data.flights)
    forbidden = set(data.forbidden_tail_flights)
    fmap = {f.flight_id: f for f in data.flights}

    copies: list[tuple[str, int]] = []
    for f in data.flights:
        for s in f.allowed_shifts:
            dep, arr = f.base_dep_min + s, f.base_arr_min + s
            if not _in_curfew(f.origin, dep, data.curfews) and not _in_curfew(f.dest, arr, data.curfews):
                copies.append((f.flight_id, s))

    conns: list[tuple[tuple[str, int], tuple[str, int]]] = []
    for fid1, s1 in copies:
        f1 = fmap[fid1]
        arr1 = f1.base_arr_min + s1
        for fid2, s2 in copies:
            if fid1 == fid2:
                continue
            f2 = fmap[fid2]
            dep2 = f2.base_dep_min + s2
            if f1.dest == f2.origin and dep2 >= arr1 + data.min_turnaround_min:
                conns.append(((fid1, s1), (fid2, s2)))

    start = {}
    conn = {}
    end = {}
    for t in data.tails:
        tid = t.tail_id
        for fid, s in copies:
            if (tid, fid) in forbidden:
                continue
            if fmap[fid].origin == t.start_airport:
                start[tid, fid, s] = model.addVar(f"s_{tid}_{fid}_{s}", vtype="B")
            end[tid, fid, s] = model.addVar(f"e_{tid}_{fid}_{s}", vtype="B")
        for c1, c2 in conns:
            if (tid, c1[0]) not in forbidden and (tid, c2[0]) not in forbidden:
                conn[tid, c1, c2] = model.addVar(f"y_{tid}_{c1[0]}_{c1[1]}_{c2[0]}_{c2[1]}", vtype="B")

    cancel = {f.flight_id: model.addVar(f"cancel_{f.flight_id}", vtype="B") for f in data.flights}

    def incoming(tid: str, c: tuple[str, int]):
        fid, s = c
        terms = []
        if (tid, fid, s) in start:
            terms.append(start[tid, fid, s])
        for c1, c2 in conns:
            if c2 == c and (tid, c1, c2) in conn:
                terms.append(conn[tid, c1, c2])
        return quicksum(terms)

    def outgoing(tid: str, c: tuple[str, int]):
        fid, s = c
        terms = []
        if (tid, fid, s) in end:
            terms.append(end[tid, fid, s])
        for c1, c2 in conns:
            if c1 == c and (tid, c1, c2) in conn:
                terms.append(conn[tid, c1, c2])
        return quicksum(terms)

    for f in data.flights:
        fcopies = [c for c in copies if c[0] == f.flight_id]
        model.addCons(
            quicksum(incoming(t.tail_id, c) for t in data.tails for c in fcopies) + cancel[f.flight_id] == 1,
            name=f"cover_{f.flight_id}",
        )

    for t in data.tails:
        tid = t.tail_id
        for c in copies:
            if (tid, c[0]) not in forbidden:
                model.addCons(incoming(tid, c) == outgoing(tid, c), name=f"flow_{tid}_{c[0]}_{c[1]}")
        model.addCons(
            quicksum(start[tid, fid, s] for (tid2, fid, s) in start if tid2 == tid) <= 1,
            name=f"one_start_{tid}",
        )

    obj_terms = []
    for t in data.tails:
        tid = t.tail_id
        for fid, s in copies:
            if (tid, fid) in forbidden:
                continue
            f = fmap[fid]
            leg_cost = (
                data.operating_costs[tid, fid]
                + data.shift_penalties[s]
                + (data.swap_penalty if tid != f.base_tail else 0.0)
            )
            obj_terms.append(leg_cost * incoming(tid, (fid, s)))
    for f in data.flights:
        obj_terms.append(data.cancel_penalty * cancel[f.flight_id])

    model.setObjective(quicksum(obj_terms), "minimize")
    model.optimize()
    if model.getStatus() != "optimal":
        return RetimingResult("INFEASIBLE", {}, (), baseline_cost, 0.0)

    assigned: dict[str, AssignedLeg] = {}
    cancelled: list[str] = []
    for f in data.flights:
        if model.getVal(cancel[f.flight_id]) > 0.5:
            cancelled.append(f.flight_id)
            continue
        for t in data.tails:
            tid = t.tail_id
            if (tid, f.flight_id) in forbidden:
                continue
            for fid, s in copies:
                if fid != f.flight_id:
                    continue
                val = 0.0
                if (tid, fid, s) in start:
                    val += model.getVal(start[tid, fid, s])
                for c1, c2 in conns:
                    if c2 == (fid, s) and (tid, c1, c2) in conn:
                        val += model.getVal(conn[tid, c1, c2])
                if val > 0.5:
                    assigned[fid] = AssignedLeg(
                        flight_id=fid,
                        tail_id=tid,
                        shift_min=s,
                        dep_min=f.base_dep_min + s,
                        arr_min=f.base_arr_min + s,
                    )

    return RetimingResult(
        status="OPTIMAL",
        assigned_legs=assigned,
        cancelled_flights=tuple(cancelled),
        baseline_cost=baseline_cost,
        total_cost=model.getObjVal(),
    )
