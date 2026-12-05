"""Reference solution for Module 05: Tail Assignment Connection Network."""

from __future__ import annotations

from pyscipopt import Model, quicksum

from modules.m05_time_space_schedules.data import TailScheduleData, TailScheduleResult


def solve_tail_assignment(data: TailScheduleData) -> TailScheduleResult:
    model = Model("tail_assignment")
    model.hideOutput()

    fids = [f.flight_id for f in data.flights]
    conns = [
        (i.flight_id, j.flight_id)
        for i in data.flights
        for j in data.flights
        if i.flight_id != j.flight_id
        and i.dest == j.origin
        and j.dep_min >= i.arr_min + data.min_turnaround_min
    ]

    start = {
        (t.tail_id, f.flight_id): model.addVar(f"s_{t.tail_id}_{f.flight_id}", vtype="B")
        for t in data.tails
        for f in data.flights
        if f.origin == t.start_airport
    }
    conn = {
        (t.tail_id, i, j): model.addVar(f"y_{t.tail_id}_{i}_{j}", vtype="B")
        for t in data.tails
        for (i, j) in conns
    }
    end = {
        (t.tail_id, f.flight_id): model.addVar(f"e_{t.tail_id}_{f.flight_id}", vtype="B")
        for t in data.tails
        for f in data.flights
    }

    def incoming(tid: str, fid: str):
        terms = []
        if (tid, fid) in start:
            terms.append(start[tid, fid])
        for i, j in conns:
            if j == fid:
                terms.append(conn[tid, i, j])
        return quicksum(terms)

    def outgoing(tid: str, fid: str):
        terms = [end[tid, fid]]
        for i, j in conns:
            if i == fid:
                terms.append(conn[tid, i, j])
        return quicksum(terms)

    for fid in fids:
        model.addCons(quicksum(incoming(t.tail_id, fid) for t in data.tails) == 1, name=f"cover_{fid}")

    for t in data.tails:
        tid = t.tail_id
        for fid in fids:
            model.addCons(incoming(tid, fid) == outgoing(tid, fid), name=f"flow_{tid}_{fid}")
        model.addCons(
            quicksum(start[tid, f.flight_id] for f in data.flights if (tid, f.flight_id) in start) <= 1,
            name=f"one_start_{tid}",
        )

    model.setObjective(
        quicksum(
            data.operating_costs[t.tail_id, fid] * incoming(t.tail_id, fid)
            for t in data.tails
            for fid in fids
        ),
        "minimize",
    )

    model.optimize()
    if model.getStatus() != "optimal":
        return TailScheduleResult("INFEASIBLE", {}, {}, 0.0)

    tail_routes: dict[str, tuple[str, ...]] = {}
    flight_to_tail: dict[str, str] = {}
    for t in data.tails:
        tid = t.tail_id
        cur = next(
            (f.flight_id for f in data.flights if (tid, f.flight_id) in start and model.getVal(start[tid, f.flight_id]) > 0.5),
            None,
        )
        route: list[str] = []
        while cur is not None:
            route.append(cur)
            flight_to_tail[cur] = tid
            cur = next(
                (j for (i, j) in conns if i == cur and model.getVal(conn[tid, i, j]) > 0.5),
                None,
            )
        tail_routes[tid] = tuple(route)

    return TailScheduleResult(
        status="OPTIMAL",
        tail_routes=tail_routes,
        flight_to_tail=flight_to_tail,
        total_cost=model.getObjVal(),
    )
