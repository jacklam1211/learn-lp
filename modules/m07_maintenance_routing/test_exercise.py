"""Diagnostic tests for Module 07: Maintenance Routing & Flight-Hour Reset."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m07_maintenance_routing.data import DEFAULT_DATA


def test_maintenance_hours_reset_and_hangar_capacity():
    solve_maintenance_routing = load_solver("07")
    res = solve_maintenance_routing(DEFAULT_DATA)
    assert res.status == "OPTIMAL"

    fmap = {f.flight_id: f for f in DEFAULT_DATA.flights}
    tmap = {t.tail_id: t for t in DEFAULT_DATA.tails}
    check_by_arc = {(c.tail_id, c.after_flight, c.before_flight): c for c in res.checks}

    # Replay every tail route independently to verify cumulative flight hours and checks
    covered: list[str] = []
    for tid, tail in tmap.items():
        route = res.tail_routes[tid]
        assert route, f"Expected non-empty route for tail {tid}."
        assert fmap[route[0]].origin == tail.start_airport

        hours = tail.init_hours + fmap[route[0]].block_hours
        assert hours <= DEFAULT_DATA.max_hours_between_checks + 1e-5, (
            f"Tail {tid} exceeds max flight hours on first flight {route[0]}: {hours:.2f}h."
        )
        covered.append(route[0])

        for prev_id, next_id in zip(route, route[1:]):
            prev_f, next_f = fmap[prev_id], fmap[next_id]
            assert prev_f.dest == next_f.origin
            gap = next_f.dep_min - prev_f.arr_min
            assert gap >= DEFAULT_DATA.min_turnaround_min

            chk = check_by_arc.get((tid, prev_id, next_id))
            if chk is not None:
                assert prev_f.dest in DEFAULT_DATA.maint_bases, (
                    f"Maintenance scheduled at non-base {prev_f.dest}."
                )
                req_gap = DEFAULT_DATA.min_turnaround_min + DEFAULT_DATA.maint_duration_min
                assert gap >= req_gap, (
                    f"Ground gap {gap}m at {prev_f.dest} insufficient for maintenance ({req_gap}m)."
                )
                hours = next_f.block_hours
            else:
                hours += next_f.block_hours

            assert hours <= DEFAULT_DATA.max_hours_between_checks + 1e-5, (
                f"Tail {tid} exceeded {DEFAULT_DATA.max_hours_between_checks}h after {next_id}: {hours:.2f}h."
            )
            covered.append(next_id)

    assert sorted(covered) == sorted(fmap.keys())

    # Verify hangar bay concurrency at every check start time
    for c in res.checks:
        concurrent = sum(
            1
            for other in res.checks
            if other.base == c.base and other.start_min <= c.start_min < other.end_min
        )
        cap = DEFAULT_DATA.hangar_capacity[c.base]
        assert concurrent <= cap, (
            f"Hangar capacity exceeded at {c.base} at t={c.start_min}: {concurrent} > {cap}."
        )

    assert len(res.checks) == 3
    assert res.maint_cost == pytest.approx(1800.0, abs=1e-2)
    assert res.total_cost == pytest.approx(9800.0, abs=1e-2)
