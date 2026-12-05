"""Reference solution for Module 05: Tail Assignment Connection Network."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m05_time_space_schedules.data import TailScheduleData, TailScheduleResult


def solve_tail_assignment(data: TailScheduleData) -> TailScheduleResult:
    solver = pywraplp.Solver.CreateSolver("SCIP")
    if solver is None:
        raise RuntimeError("SCIP solver unavailable.")

    fids = [f.flight_id for f in data.flights]
    fmap = {f.flight_id: f for f in data.flights}
    conns = [
        (i.flight_id, j.flight_id)
        for i in data.flights
        for j in data.flights
        if i.flight_id != j.flight_id
        and i.dest == j.origin
        and j.dep_min >= i.arr_min + data.min_turnaround_min
    ]

    start = {
        (t.tail_id, f.flight_id): solver.BoolVar(f"s_{t.tail_id}_{f.flight_id}")
        for t in data.tails
        for f in data.flights
        if f.origin == t.start_airport
    }
    conn = {
        (t.tail_id, i, j): solver.BoolVar(f"y_{t.tail_id}_{i}_{j}")
        for t in data.tails
        for (i, j) in conns
    }
    end = {
        (t.tail_id, f.flight_id): solver.BoolVar(f"e_{t.tail_id}_{f.flight_id}")
        for t in data.tails
        for f in data.flights
    }

    # Incoming expression helper per (tail, flight)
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

    # 1. Exact flight coverage
    for fid in fids:
        solver.Add(solver.Sum(incoming(t.tail_id, fid) for t in data.tails) == 1, f"cover_{fid}")

    # 2. Per-tail flow conservation & 3. At most one start
    for t in data.tails:
        tid = t.tail_id
        for fid in fids:
            solver.Add(incoming(tid, fid) == outgoing(tid, fid), f"flow_{tid}_{fid}")
        solver.Add(
            solver.Sum(start[tid, f.flight_id] for f in data.flights if (tid, f.flight_id) in start) <= 1,
            f"one_start_{tid}",
        )

    solver.Minimize(
        solver.Sum(
            data.operating_costs[t.tail_id, fid] * incoming(t.tail_id, fid)
            for t in data.tails
            for fid in fids
        )
    )

    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return TailScheduleResult("INFEASIBLE", {}, {}, 0.0)

    tail_routes: dict[str, tuple[str, ...]] = {}
    flight_to_tail: dict[str, str] = {}
    for t in data.tails:
        tid = t.tail_id
        cur = next(
            (f.flight_id for f in data.flights if (tid, f.flight_id) in start and start[tid, f.flight_id].solution_value() > 0.5),
            None,
        )
        route: list[str] = []
        while cur is not None:
            route.append(cur)
            flight_to_tail[cur] = tid
            cur = next(
                (j for (i, j) in conns if i == cur and conn[tid, i, j].solution_value() > 0.5),
                None,
            )
        tail_routes[tid] = tuple(route)

    return TailScheduleResult(
        status="OPTIMAL",
        tail_routes=tail_routes,
        flight_to_tail=flight_to_tail,
        total_cost=solver.Objective().Value(),
    )
