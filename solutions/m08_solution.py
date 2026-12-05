"""Reference solution for Module 08: Integrated Flight & Maintenance Capstone."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m08_capstone_optimizer.data import (
    CapstoneAssignedLeg,
    CapstoneData,
    CapstoneMaintCheck,
    CapstoneResult,
    InfeasibilityReport,
)


def _in_curfew(airport: str, t_min: int, curfews: dict[str, tuple[int, int]]) -> bool:
    if airport not in curfews:
        return False
    cs, ce = curfews[airport]
    return cs <= t_min < ce


def _solve_core(
    data: CapstoneData,
    time_limit_sec: float,
    elastic: bool = False,
):
    model = Model("integrated_schedule")
    model.hideOutput()
    model.setParam("limits/time", time_limit_sec)

    fmap = {f.flight_id: f for f in data.flights}
    forbidden = set(data.forbidden_tail_flights)
    maint_bases = set(data.maint_bases)
    H_max = data.max_hours_between_checks
    req_maint_gap = data.min_turnaround_min + data.maint_duration_min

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

    maint_conns = [
        (c1, c2)
        for (c1, c2) in conns
        if fmap[c1[0]].dest in maint_bases
        and (fmap[c2[0]].base_dep_min + c2[1]) - (fmap[c1[0]].base_arr_min + c1[1]) >= req_maint_gap
    ]

    start = {}
    conn = {}
    end = {}
    maint = {}
    for t in data.tails:
        tid = t.tail_id
        for fid, s in copies:
            if (tid, fid) in forbidden:
                continue
            f = fmap[fid]
            if f.origin == t.start_airport and (elastic or t.init_hours + f.block_hours <= H_max + 1e-6):
                start[tid, fid, s] = model.addVar(f"s_{tid}_{fid}_{s}", vtype="B")
            end[tid, fid, s] = model.addVar(f"e_{tid}_{fid}_{s}", vtype="B")
        for c1, c2 in conns:
            if (tid, c1[0]) not in forbidden and (tid, c2[0]) not in forbidden:
                conn[tid, c1, c2] = model.addVar(f"y_{tid}_{c1}_{c2}", vtype="B")
        for c1, c2 in maint_conns:
            if (tid, c1[0]) not in forbidden and (tid, c2[0]) not in forbidden:
                maint[tid, c1, c2] = model.addVar(f"m_{tid}_{c1}_{c2}", vtype="B")

    cancel = {f.flight_id: model.addVar(f"cancel_{f.flight_id}", vtype="B") for f in data.flights}

    hours_upper = H_max + (20.0 if elastic else 0.0)
    cum_hours = {
        (t.tail_id, fid): model.addVar(f"h_{t.tail_id}_{fid}", vtype="C", lb=0.0, ub=hours_upper)
        for t in data.tails
        for fid in fmap
    }
    hours_excess = {
        (t.tail_id, fid): model.addVar(
            f"hex_{t.tail_id}_{fid}", vtype="C", lb=0.0, ub=20.0 if elastic else 0.0
        )
        for t in data.tails
        for fid in fmap
    }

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

    M_big = hours_upper
    for t in data.tails:
        tid = t.tail_id
        for c in copies:
            if (tid, c[0]) not in forbidden:
                model.addCons(incoming(tid, c) == outgoing(tid, c), name=f"flow_{tid}_{c}")
        model.addCons(
            quicksum(start[tid, fid, s] for (tid2, fid, s) in start if tid2 == tid) <= 1,
            name=f"one_start_{tid}",
        )
        for fid, f in fmap.items():
            model.addCons(cum_hours[tid, fid] <= H_max + hours_excess[tid, fid], name=f"hmax_{tid}_{fid}")
            s_sum = quicksum(start[tid, fid, s] for s in f.allowed_shifts if (tid, fid, s) in start)
            model.addCons(cum_hours[tid, fid] >= (t.init_hours + f.block_hours) * s_sum, name=f"hinit_{tid}_{fid}")

        for c1, c2 in conns:
            if (tid, c1, c2) not in conn:
                continue
            fid1, fid2 = c1[0], c2[0]
            dur2 = fmap[fid2].block_hours
            m_var = maint[tid, c1, c2] if (tid, c1, c2) in maint else 0
            if (tid, c1, c2) in maint:
                model.addCons(maint[tid, c1, c2] <= conn[tid, c1, c2], name=f"mlink_{tid}_{c1}_{c2}")
            model.addCons(
                cum_hours[tid, fid2]
                >= cum_hours[tid, fid1] + dur2 - (M_big + dur2) * (1 - conn[tid, c1, c2]) - M_big * m_var,
                name=f"hprop_{tid}_{c1}_{c2}",
            )
            model.addCons(cum_hours[tid, fid2] >= dur2 * conn[tid, c1, c2], name=f"hmin_{tid}_{c1}_{c2}")

    hangar_slacks = {}
    for base in data.maint_bases:
        base_arcs = [(c1, c2) for (c1, c2) in maint_conns if fmap[c1[0]].dest == base]
        start_times = sorted({fmap[c1[0]].base_arr_min + c1[1] for c1, _ in base_arcs})
        for tau in start_times:
            overlapping = [
                maint[t.tail_id, c1, c2]
                for t in data.tails
                for (c1, c2) in base_arcs
                if (t.tail_id, c1, c2) in maint
                and (fmap[c1[0]].base_arr_min + c1[1]) <= tau < (fmap[c1[0]].base_arr_min + c1[1] + data.maint_duration_min)
            ]
            if overlapping:
                slk = model.addVar(f"hslk_{base}_{tau}", vtype="C", lb=0.0, ub=10.0 if elastic else 0.0)
                hangar_slacks[base, tau] = slk
                model.addCons(quicksum(overlapping) <= data.hangar_capacity[base] + slk, name=f"hangar_{base}_{tau}")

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

    cancel_w = 100_000.0 if elastic else data.cancel_penalty
    obj_terms.append(cancel_w * quicksum(cancel.values()))
    obj_terms.append(data.maint_cost * quicksum(maint.values()))
    if elastic:
        obj_terms.append(10_000.0 * quicksum(hours_excess.values()))
        obj_terms.append(10_000.0 * quicksum(hangar_slacks.values()))

    model.setObjective(quicksum(obj_terms), "minimize")
    model.optimize()
    return model, copies, conns, start, conn, maint, cancel, cum_hours, hours_excess, hangar_slacks


def solve_integrated_schedule(data: CapstoneData, time_limit_sec: float = 10.0) -> CapstoneResult:
    model, copies, conns, start, conn, maint, cancel, cum_hours, _, _ = _solve_core(
        data, time_limit_sec, elastic=False
    )
    status = model.getStatus()
    if status not in ("optimal", "timelimit", "gaplimit") or model.getNSols() == 0:
        return CapstoneResult("INFEASIBLE", {}, (), {}, (), {}, data.baseline_total_cost, 0.0, 1.0)

    fmap = {f.flight_id: f for f in data.flights}
    assigned: dict[str, CapstoneAssignedLeg] = {}
    cancelled = tuple(f.flight_id for f in data.flights if model.getVal(cancel[f.flight_id]) > 0.5)
    tail_routes: dict[str, tuple[str, ...]] = {}
    checks: list[CapstoneMaintCheck] = []
    flight_cum: dict[str, float] = {}

    for t in data.tails:
        tid = t.tail_id
        cur_copy = next(
            ((fid, s) for (tid2, fid, s) in start if tid2 == tid and model.getVal(start[tid2, fid, s]) > 0.5),
            None,
        )
        route: list[str] = []
        while cur_copy is not None:
            fid, s = cur_copy
            f = fmap[fid]
            route.append(fid)
            assigned[fid] = CapstoneAssignedLeg(
                flight_id=fid,
                tail_id=tid,
                shift_min=s,
                dep_min=f.base_dep_min + s,
                arr_min=f.base_arr_min + s,
            )
            flight_cum[fid] = model.getVal(cum_hours[tid, fid])
            nxt_copy = next(
                (c2 for (c1, c2) in conns if c1 == cur_copy and (tid, c1, c2) in conn and model.getVal(conn[tid, c1, c2]) > 0.5),
                None,
            )
            if nxt_copy is not None and (tid, cur_copy, nxt_copy) in maint and model.getVal(maint[tid, cur_copy, nxt_copy]) > 0.5:
                arr_t = f.base_arr_min + s
                checks.append(
                    CapstoneMaintCheck(
                        tail_id=tid,
                        base=f.dest,
                        after_flight=fid,
                        before_flight=nxt_copy[0],
                        start_min=arr_t,
                        end_min=arr_t + data.maint_duration_min,
                    )
                )
            cur_copy = nxt_copy
        tail_routes[tid] = tuple(route)

    return CapstoneResult(
        status="OPTIMAL" if status == "optimal" else "FEASIBLE",
        assigned_legs=assigned,
        cancelled_flights=cancelled,
        tail_routes=tail_routes,
        checks=tuple(checks),
        flight_cum_hours=flight_cum,
        baseline_cost=data.baseline_total_cost,
        total_cost=model.getObjVal(),
        mip_gap=0.0 if status == "optimal" else model.getGap(),
    )


def diagnose_infeasible_schedule(data: CapstoneData) -> InfeasibilityReport:
    base_res = solve_integrated_schedule(data, time_limit_sec=5.0)
    if base_res.status == "OPTIMAL" and not base_res.cancelled_flights:
        return InfeasibilityReport(True, (), (), ())

    model, _, _, _, _, _, cancel, _, hours_excess, hangar_slacks = _solve_core(
        data, time_limit_sec=5.0, elastic=True
    )
    dropped = tuple(f.flight_id for f in data.flights if model.getVal(cancel[f.flight_id]) > 0.5)
    h_viols = tuple(
        f"{tid}/{fid}:+{model.getVal(var):.2f}h"
        for (tid, fid), var in hours_excess.items()
        if model.getVal(var) > 1e-4
    )
    hangar_viols = tuple(
        f"{base}@{tau}:+{model.getVal(var):.1f}"
        for (base, tau), var in hangar_slacks.items()
        if model.getVal(var) > 1e-4
    )
    return InfeasibilityReport(
        is_feasible_without_relaxation=False,
        dropped_flights=dropped,
        hours_violations=h_viols,
        hangar_violations=hangar_viols,
    )
