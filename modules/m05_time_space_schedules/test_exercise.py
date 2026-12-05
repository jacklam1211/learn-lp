"""Diagnostic tests for Module 05: Time-Space & Connection Networks."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m05_time_space_schedules.data import DEFAULT_DATA


def test_tail_assignment_continuity_turnaround_and_cost():
    solve_tail_assignment = load_solver("05")
    res = solve_tail_assignment(DEFAULT_DATA)
    assert res.status == "OPTIMAL"

    flights_by_id = {f.flight_id: f for f in DEFAULT_DATA.flights}
    tails_by_id = {t.tail_id: t for t in DEFAULT_DATA.tails}

    seen_flights: list[str] = []
    for tail_id, route in res.tail_routes.items():
        tail = tails_by_id[tail_id]
        if not route:
            continue
        first = flights_by_id[route[0]]
        assert first.origin == tail.start_airport, (
            f"Tail {tail_id} starts at {tail.start_airport}, but first flight {first.flight_id} "
            f"departs from {first.origin}."
        )
        for prev_id, next_id in zip(route, route[1:]):
            prev_f, next_f = flights_by_id[prev_id], flights_by_id[next_id]
            assert prev_f.dest == next_f.origin, (
                f"Spatial discontinuity on tail {tail_id}: {prev_id} lands at {prev_f.dest}, "
                f"but {next_id} departs from {next_f.origin}."
            )
            gap = next_f.dep_min - prev_f.arr_min
            assert gap >= DEFAULT_DATA.min_turnaround_min, (
                f"Turnaround violation on tail {tail_id} between {prev_id} and {next_id}: "
                f"gap is {gap} min < required {DEFAULT_DATA.min_turnaround_min} min."
            )
        seen_flights.extend(route)

    assert sorted(seen_flights) == sorted(flights_by_id.keys()), (
        f"Flight coverage mismatch. Covered={sorted(seen_flights)}, expected={sorted(flights_by_id)}."
    )
    assert res.total_cost == pytest.approx(9000.0, abs=1e-2)
    assert res.tail_routes["N101"] == ("FL01", "FL04", "FL07")
    assert res.tail_routes["N102"] == ("FL02", "FL05", "FL08")
    assert res.tail_routes["N103"] == ("FL03", "FL06", "FL09")
