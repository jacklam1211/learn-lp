"""Diagnostic tests for Module 08: Integrated Flight & Maintenance Capstone."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m08_capstone_optimizer.data import DEFAULT_DATA, IMPOSSIBLE_HOURS_DATA


def test_integrated_schedule_beats_baseline_and_respects_all_aviation_rules():
    solve_integrated_schedule = load_solver("08", "solve_integrated_schedule")
    res = solve_integrated_schedule(DEFAULT_DATA, time_limit_ms=10_000)
    assert res.status in {"OPTIMAL", "FEASIBLE"}
    assert len(res.cancelled_flights) == 0, f"Unexpected cancellations: {res.cancelled_flights}"
    assert res.mip_gap <= 0.01 + 1e-6

    fmap = {f.flight_id: f for f in DEFAULT_DATA.flights}
    tmap = {t.tail_id: t for t in DEFAULT_DATA.tails}
    check_by_arc = {(c.tail_id, c.after_flight, c.before_flight): c for c in res.checks}

    # Check curfews and compatibility
    for fid, leg in res.assigned_legs.items():
        f = fmap[fid]
        assert (leg.tail_id, fid) not in DEFAULT_DATA.forbidden_tail_flights
        for airport, ev in ((f.origin, leg.dep_min), (f.dest, leg.arr_min)):
            if airport in DEFAULT_DATA.curfews:
                cs, ce = DEFAULT_DATA.curfews[airport]
                assert not (cs <= ev < ce), f"Curfew violation at {airport} for {fid}."

    # Independently replay tail routes, turnaround, and cumulative flight hours
    covered: list[str] = []
    for tid, tail in tmap.items():
        route = res.tail_routes[tid]
        assert route, f"Tail {tid} has empty route."
        first_leg = res.assigned_legs[route[0]]
        assert fmap[route[0]].origin == tail.start_airport

        hours = tail.init_hours + fmap[route[0]].block_hours
        assert hours <= DEFAULT_DATA.max_hours_between_checks + 1e-5
        covered.append(route[0])

        for prev_id, next_id in zip(route, route[1:]):
            prev_leg, next_leg = res.assigned_legs[prev_id], res.assigned_legs[next_id]
            prev_f, next_f = fmap[prev_id], fmap[next_id]
            assert prev_f.dest == next_f.origin
            gap = next_leg.dep_min - prev_leg.arr_min
            assert gap >= DEFAULT_DATA.min_turnaround_min, (
                f"Turnaround violation on {tid} ({prev_id}->{next_id}): {gap}m."
            )

            chk = check_by_arc.get((tid, prev_id, next_id))
            if chk is not None:
                assert prev_f.dest in DEFAULT_DATA.maint_bases
                assert gap >= DEFAULT_DATA.min_turnaround_min + DEFAULT_DATA.maint_duration_min
                hours = next_f.block_hours
            else:
                hours += next_f.block_hours
            assert hours <= DEFAULT_DATA.max_hours_between_checks + 1e-5, (
                f"Tail {tid} exceeded {DEFAULT_DATA.max_hours_between_checks}h at {next_id}: {hours:.2f}h."
            )
            covered.append(next_id)

    assert sorted(covered) == sorted(fmap.keys())

    # Hangar capacity check
    for c in res.checks:
        concurrent = sum(
            1 for o in res.checks if o.base == c.base and o.start_min <= c.start_min < o.end_min
        )
        assert concurrent <= DEFAULT_DATA.hangar_capacity[c.base]

    # Must strictly improve over baseline (17500 -> 16180, shifting C06 +30m to avoid ORD hangar conflict)
    assert res.total_cost < res.baseline_cost
    assert res.total_cost == pytest.approx(16_180.0, abs=1e-2)


def test_infeasibility_diagnosis_pinpoints_flight_hour_conflict():
    diagnose = load_solver("08", "diagnose_infeasible_schedule")
    report = diagnose(IMPOSSIBLE_HOURS_DATA)
    assert not report.is_feasible_without_relaxation
    assert len(report.hours_violations) + len(report.dropped_flights) >= 1
    combined = " ".join(report.hours_violations + report.dropped_flights)
    assert "N403" in combined or "C03" in combined
