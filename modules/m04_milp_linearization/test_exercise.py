"""Diagnostic tests for Module 04: MILP, Binary Decisions & Big-M."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m04_milp_linearization.data import DEFAULT_DATA


def test_fleet_assignment_and_hangar_linking():
    solve_fleet_and_hangar = load_solver("04")
    res = solve_fleet_and_hangar(DEFAULT_DATA)
    assert res.status == "OPTIMAL"

    # 1. Exact coverage
    for f in DEFAULT_DATA.flights:
        assert f.flight_id in res.assigned_fleet, f"Flight {f.flight_id} is unassigned."
        k = res.assigned_fleet[f.flight_id]
        assert k in DEFAULT_DATA.fleets, f"Flight {f.flight_id} assigned to unknown fleet {k}."

    # 2. Curfews / forbidden pairs
    for fid, fk in DEFAULT_DATA.forbidden_pairs:
        assert res.assigned_fleet[fid] != fk, (
            f"Curfew/compatibility violation: {fid} was assigned to forbidden fleet {fk}."
        )

    # 3. Fleet capacity
    for k in DEFAULT_DATA.fleets:
        used = sum(1 for fid, fk in res.assigned_fleet.items() if fk == k)
        assert used <= DEFAULT_DATA.fleet_max_flights[k], (
            f"Fleet {k} assigned {used} flights > limit {DEFAULT_DATA.fleet_max_flights[k]}."
        )

    # 4. Big-M hangar linking
    open_set = set(res.open_hangars)
    for f in DEFAULT_DATA.flights:
        if res.assigned_fleet[f.flight_id] == DEFAULT_DATA.hangar_required_fleet and f.dest in DEFAULT_DATA.hangar_airports:
            assert f.dest in open_set, (
                f"Hangar linking violation: {f.flight_id} uses {DEFAULT_DATA.hangar_required_fleet} "
                f"landing at {f.dest}, but hangar {f.dest} is not open."
            )

    # 5. Optimal trade-off: consolidate B737 onto F0+F1 (ORD), keep A320 elsewhere -> total 30600
    assert open_set == {"ORD"}
    assert res.assigned_fleet["F0"] == "B737"
    assert res.assigned_fleet["F1"] == "B737"
    assert res.operating_cost == pytest.approx(29100.0, abs=1e-2)
    assert res.hangar_cost == pytest.approx(1500.0, abs=1e-2)
    assert res.total_cost == pytest.approx(30600.0, abs=1e-2)
