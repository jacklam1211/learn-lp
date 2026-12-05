"""Diagnostic tests for Module 06: Schedule Retiming & Tail Swaps."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m06_schedule_retiming.data import DEFAULT_DATA


def test_retiming_swaps_curfews_and_cost_reduction():
    solve_schedule_retiming = load_solver("06")
    res = solve_schedule_retiming(DEFAULT_DATA)
    assert res.status == "OPTIMAL"
    assert len(res.cancelled_flights) == 0, f"Unexpected cancellations: {res.cancelled_flights}"

    fmap = {f.flight_id: f for f in DEFAULT_DATA.flights}
    tmap = {t.tail_id: t for t in DEFAULT_DATA.tails}

    # Check compatibility, shift validity, and curfews
    for fid, f in fmap.items():
        leg = res.assigned_legs[fid]
        assert leg.shift_min in f.allowed_shifts, f"Invalid shift {leg.shift_min} for {fid}."
        assert (leg.tail_id, fid) not in DEFAULT_DATA.forbidden_tail_flights, (
            f"Compatibility violation: tail {leg.tail_id} cannot fly {fid}."
        )
        for airport, event_time in ((f.origin, leg.dep_min), (f.dest, leg.arr_min)):
            if airport in DEFAULT_DATA.curfews:
                cs, ce = DEFAULT_DATA.curfews[airport]
                assert not (cs <= event_time < ce), (
                    f"Curfew violation at {airport}: {fid} event at {event_time} inside [{cs}, {ce})."
                )

    # Check per-tail chronology, spatial continuity, and turnaround
    for tid, tail in tmap.items():
        legs = sorted((leg for leg in res.assigned_legs.values() if leg.tail_id == tid), key=lambda x: x.dep_min)
        if not legs:
            continue
        assert fmap[legs[0].flight_id].origin == tail.start_airport, (
            f"Tail {tid} starts at {tail.start_airport}, but first leg {legs[0].flight_id} leaves {fmap[legs[0].flight_id].origin}."
        )
        for prev_leg, next_leg in zip(legs, legs[1:]):
            prev_f, next_f = fmap[prev_leg.flight_id], fmap[next_leg.flight_id]
            assert prev_f.dest == next_f.origin, (
                f"Spatial gap on {tid}: {prev_leg.flight_id}->{next_leg.flight_id}."
            )
            gap = next_leg.dep_min - prev_leg.arr_min
            assert gap >= DEFAULT_DATA.min_turnaround_min, (
                f"Turnaround violation on {tid} ({prev_leg.flight_id}->{next_leg.flight_id}): {gap}m < {DEFAULT_DATA.min_turnaround_min}m."
            )

    # Verify cost improvement over baseline (8800 -> 7300)
    assert res.baseline_cost == pytest.approx(8800.0, abs=1e-2)
    assert res.total_cost < res.baseline_cost, "Optimized schedule must beat baseline cost."
    assert res.total_cost == pytest.approx(7300.0, abs=1e-2)
