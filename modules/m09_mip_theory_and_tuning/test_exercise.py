"""Diagnostic tests for Module 09: MIP Theory, LP Relaxations & Symmetry Breaking."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m09_mip_theory_and_tuning.data import (
    DEFAULT_BASE_DATA,
    DEFAULT_CREW_DATA,
    NO_OVERTIME_CREW_DATA,
)


def test_weak_vs_tight_lp_relaxation_and_milp():
    compare_fn = load_solver("09", "compare_relaxation_tightness")
    res = compare_fn(DEFAULT_BASE_DATA)
    assert res.status == "OPTIMAL"

    # Verify assignments obey coverage, capacity, and open-base linking
    assert set(res.assigned_base.keys()) == set(DEFAULT_BASE_DATA.aircraft)
    open_set = set(res.open_bases)
    for a, b in res.assigned_base.items():
        assert b in open_set, f"Aircraft {a} assigned to closed base {b}."
    for b in DEFAULT_BASE_DATA.bases:
        cnt = sum(1 for ab in res.assigned_base.values() if ab == b)
        assert cnt <= DEFAULT_BASE_DATA.max_aircraft_per_base, (
            f"Base {b} assigned {cnt} aircraft > cap {DEFAULT_BASE_DATA.max_aircraft_per_base}."
        )

    assert res.milp_optimal_cost == pytest.approx(11_100.0, abs=1e-2)
    assert res.weak_lp_bound == pytest.approx(7_500.0, abs=1e-2)
    assert res.tight_lp_bound == pytest.approx(10_400.0, abs=1e-2)
    assert res.tight_lp_bound > res.weak_lp_bound
    assert res.tight_gap_pct < res.weak_gap_pct
    assert res.tight_gap_pct == pytest.approx(100.0 * (11_100.0 - 10_400.0) / 11_100.0, abs=1e-2)
    assert res.weak_bb_nodes >= 0 and res.tight_bb_nodes >= 0


def test_crew_shift_intvar_and_symmetry_breaking():
    solve_crew = load_solver("09", "solve_crew_shift_allocation")

    res_sym = solve_crew(DEFAULT_CREW_DATA, break_symmetry=True)
    assert res_sym.status == "OPTIMAL"
    assert res_sym.total_cost == pytest.approx(3500.0, abs=1e-2)
    assert res_sym.active_teams == 3
    assert sum(res_sym.team_overtime) == 2

    all_tasks = [tid for group in res_sym.team_tasks for tid in group]
    expected_tasks = [t.task_id for t in DEFAULT_CREW_DATA.tasks]
    assert sorted(all_tasks) == sorted(expected_tasks), "Every task must be assigned exactly once."

    for k in range(DEFAULT_CREW_DATA.num_teams):
        ot = res_sym.team_overtime[k]
        hrs = res_sym.team_hours[k]
        assert 0 <= ot <= DEFAULT_CREW_DATA.max_overtime_hours
        if hrs == 0:
            assert ot == 0
        else:
            assert hrs <= DEFAULT_CREW_DATA.regular_hours_cap + ot

    # Symmetry breaking forces canonical non-increasing team hours
    assert list(res_sym.team_hours) == sorted(res_sym.team_hours, reverse=True), (
        f"Expected non-increasing team_hours with break_symmetry=True, got {res_sym.team_hours}."
    )

    # Without symmetry breaking, optimal cost must still match
    res_nosym = solve_crew(DEFAULT_CREW_DATA, break_symmetry=False)
    assert res_nosym.status == "OPTIMAL"
    assert res_nosym.total_cost == pytest.approx(res_sym.total_cost, abs=1e-2)

    # Higher regular cap eliminates overtime completely
    res_no_ot = solve_crew(NO_OVERTIME_CREW_DATA, break_symmetry=True)
    assert res_no_ot.status == "OPTIMAL"
    assert res_no_ot.total_cost == pytest.approx(3000.0, abs=1e-2)
    assert sum(res_no_ot.team_overtime) == 0
