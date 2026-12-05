"""Diagnostic tests for Module 02: Duality, Sensitivity & Soft Constraints."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m02_sensitivity_soft_constraints.data import DEFAULT_DATA, SlotData


def test_slot_allocation_and_shadow_prices():
    solve_slot_allocation = load_solver("02")
    res = solve_slot_allocation(DEFAULT_DATA)
    assert res.status == "OPTIMAL"

    for b in DEFAULT_DATA.banks:
        alloc = res.allocated[b]
        short = res.shortfall[b]
        assert alloc >= -1e-6 and short >= -1e-6, f"Negative allocation/shortfall in bank {b}."
        assert alloc + short == pytest.approx(DEFAULT_DATA.demand[b], abs=1e-5), (
            f"Bank {b}: allocated ({alloc}) + shortfall ({short}) != demand ({DEFAULT_DATA.demand[b]})."
        )
        assert alloc <= DEFAULT_DATA.slot_capacity[b] + 1e-5, (
            f"Bank {b}: allocated ({alloc}) exceeds slot capacity ({DEFAULT_DATA.slot_capacity[b]})."
        )

    total_alloc = sum(res.allocated.values())
    assert total_alloc <= DEFAULT_DATA.max_total_flights + 1e-5, (
        f"Total allocated ({total_alloc}) exceeds global ATC cap ({DEFAULT_DATA.max_total_flights})."
    )

    # Optimal allocation drops 2 extra flights from cheapest penalty net margin bank (MIDDAY)
    assert res.allocated["PEAK_AM"] == pytest.approx(20.0, abs=1e-4)
    assert res.allocated["PEAK_PM"] == pytest.approx(20.0, abs=1e-4)
    assert res.allocated["MIDDAY"] == pytest.approx(16.0, abs=1e-4)
    assert res.shortfall["MIDDAY"] == pytest.approx(2.0, abs=1e-4)

    # Shadow prices: binding PEAK_AM saves (1100 - 610) = 490; PEAK_PM saves (1300 - 610) = 690
    assert res.slot_shadow_prices["MIDDAY"] == pytest.approx(0.0, abs=1e-4)
    assert res.slot_shadow_prices["PEAK_AM"] == pytest.approx(-490.0, abs=1e-3)
    assert res.slot_shadow_prices["PEAK_PM"] == pytest.approx(-690.0, abs=1e-3)
    assert res.global_cap_shadow_price == pytest.approx(-610.0, abs=1e-3)


def test_shadow_price_prediction_matches_reoptimization():
    """Verify marginal LP shadow price predicts actual cost savings of +1 PEAK_PM slot."""
    solve_slot_allocation = load_solver("02")
    base = solve_slot_allocation(DEFAULT_DATA)

    bumped_cap = dict(DEFAULT_DATA.slot_capacity)
    bumped_cap["PEAK_PM"] += 1.0
    bumped = SlotData(
        banks=DEFAULT_DATA.banks,
        demand=DEFAULT_DATA.demand,
        slot_capacity=bumped_cap,
        operating_cost=DEFAULT_DATA.operating_cost,
        shortfall_penalty=DEFAULT_DATA.shortfall_penalty,
        max_total_flights=DEFAULT_DATA.max_total_flights,
    )
    res_bumped = solve_slot_allocation(bumped)
    actual_delta = res_bumped.total_cost - base.total_cost
    assert actual_delta == pytest.approx(base.slot_shadow_prices["PEAK_PM"], abs=1e-2)
