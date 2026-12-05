"""Reference solution for Module 07: Maintenance Routing & Flight-Hour Reset."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m07_maintenance_routing.data import MaintenanceCheck, MaintenanceData, MaintenanceResult


def solve_maintenance_routing(data: MaintenanceData) -> MaintenanceResult:
    solver = pywraplp.Solver.CreateSolver("SCIP")
    if solver is None:
        raise RuntimeError("SCIP solver unavailable.")

    fids = [f.flight_id for f in data.flights]
    fmap = {f.flight_id: f for f in data.flights}
    H_max = data.max_hours_between_checks
    req_maint_gap = data.min_turnaround_min + data.maint_duration_min
    maint_bases = set(data.maint_bases)

    conns = [
        (i.flight_id, j.flight_id)
        for i in data.flights
        for j in data.flights
        if i.flight_id != j.flight_id
        and i.dest == j.origin
        and j.dep_min >= i.arr_min + data.min_turnaround_min
    ]
    maint_conns = [
        (i, j)
        for (i, j) in conns
        if fmap[i].dest in maint_bases and (fmap[j].dep_min - fmap[i].arr_min) >= req_maint_gap
    ]

    start = {}
    for t in data.tails:
        for f in data.flights:
            if f.origin == t.start_airport and t.init_hours + f.block_hours <= H_max + 1e-6:
                start[t.tail_id, f.flight_id] = solver.BoolVar(f"s_{t.tail_id}_{f.flight_id}")

    conn = {
        (t.tail_id, i, j): solver.BoolVar(f"y_{t.tail_id}_{i}_{j}")
        for t in data.tails
        for (i, j) in conns
    }
    end = {
        (t.tail_id, fid): solver.BoolVar(f"e_{t.tail_id}_{fid}")
        for t in data.tails
        for fid in fids
    }
    maint = {
        (t.tail_id, i, j): solver.BoolVar(f"m_{t.tail_id}_{i}_{j}")
        for t in data.tails
        for (i, j) in maint_conns
    }
    cum_hours = {
        (t.tail_id, fid): solver.NumVar(0.0, H_max, f"h_{t.tail_id}_{fid}")
        for t in data.tails
        for fid in fids
    }

    def incoming(tid: str, fid: str):
        terms = []
        if (tid, fid) in start:
            terms.append(start[tid, fid])
        for i, j in conns:
            if j == fid:
                terms.append(conn[tid, i, j])
        return solver.Sum(terms)

    def outgoing(tid: str, fid: str):
        terms = [end[tid, fid]]
        for i, j in conns:
            if i == fid:
                terms.append(conn[tid, i, j])
        return solver.Sum(terms)

    for fid in fids:
        solver.Add(solver.Sum(incoming(t.tail_id, fid) for t in data.tails) == 1, f"cover_{fid}")

    for t in data.tails:
        tid = t.tail_id
        for fid in fids:
            solver.Add(incoming(tid, fid) == outgoing(tid, fid), f"flow_{tid}_{fid}")
            if (tid, fid) in start:
                solver.Add(
                    cum_hours[tid, fid] >= (t.init_hours + fmap[fid].block_hours) * start[tid, fid],
                    f"init_h_{tid}_{fid}",
                )
        solver.Add(
            solver.Sum(start[tid, fid] for fid in fids if (tid, fid) in start) <= 1,
            f"one_start_{tid}",
        )

        for i, j in conns:
            dur_j = fmap[j].block_hours
            m_var = maint[tid, i, j] if (tid, i, j) in maint else 0
            if (tid, i, j) in maint:
                solver.Add(maint[tid, i, j] <= conn[tid, i, j], f"m_link_{tid}_{i}_{j}")
            solver.Add(
                cum_hours[tid, j]
                >= cum_hours[tid, i] + dur_j - (H_max + dur_j) * (1 - conn[tid, i, j]) - H_max * m_var,
                f"h_prop_{tid}_{i}_{j}",
            )
            solver.Add(cum_hours[tid, j] >= dur_j * conn[tid, i, j], f"h_min_{tid}_{i}_{j}")

    # Hangar capacity per base and maintenance start time
    for base in data.maint_bases:
        base_arcs = [(i, j) for (i, j) in maint_conns if fmap[i].dest == base]
        start_times = sorted({fmap[i].arr_min for i, _ in base_arcs})
        for tau in start_times:
            overlapping = [
                maint[t.tail_id, i, j]
                for t in data.tails
                for (i, j) in base_arcs
                if fmap[i].arr_min <= tau < fmap[i].arr_min + data.maint_duration_min
            ]
            if overlapping:
                solver.Add(solver.Sum(overlapping) <= data.hangar_capacity[base], f"hangar_{base}_{tau}")

    op_expr = solver.Sum(
        data.operating_costs[t.tail_id, fid] * incoming(t.tail_id, fid)
        for t in data.tails
        for fid in fids
    )
    maint_expr = data.maint_cost * solver.Sum(maint.values())
    solver.Minimize(op_expr + maint_expr)

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return MaintenanceResult("INFEASIBLE", {}, (), {}, 0.0, 0.0, 0.0)

    tail_routes: dict[str, tuple[str, ...]] = {}
    checks: list[MaintenanceCheck] = []
    flight_cum: dict[str, float] = {}

    for t in data.tails:
        tid = t.tail_id
        cur = next(
            (fid for fid in fids if (tid, fid) in start and start[tid, fid].solution_value() > 0.5),
            None,
        )
        route: list[str] = []
        while cur is not None:
            route.append(cur)
            flight_cum[cur] = cum_hours[tid, cur].solution_value()
            nxt = next(
                (j for (i, j) in conns if i == cur and conn[tid, i, j].solution_value() > 0.5),
                None,
            )
            if nxt is not None and (tid, cur, nxt) in maint and maint[tid, cur, nxt].solution_value() > 0.5:
                arr_t = fmap[cur].arr_min
                checks.append(
                    MaintenanceCheck(
                        tail_id=tid,
                        base=fmap[cur].dest,
                        after_flight=cur,
                        before_flight=nxt,
                        start_min=arr_t,
                        end_min=arr_t + data.maint_duration_min,
                    )
                )
            cur = nxt
        tail_routes[tid] = tuple(route)

    m_cost = len(checks) * data.maint_cost
    total = solver.Objective().Value()
    return MaintenanceResult(
        status="OPTIMAL",
        tail_routes=tail_routes,
        checks=tuple(checks),
        flight_cum_hours=flight_cum,
        operating_cost=total - m_cost,
        maint_cost=m_cost,
        total_cost=total,
    )
