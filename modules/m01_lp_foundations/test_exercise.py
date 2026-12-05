"""Diagnostic tests for Module 01: LP Foundations & Geometry."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m01_lp_foundations.data import DEFAULT_DATA, TIGHT_CO2_DATA, FuelBlendData


def _validate_blend(data: FuelBlendData) -> None:
    solve_fuel_blend = load_solver("01")
    res = solve_fuel_blend(data)
    assert res.status == "OPTIMAL", f"Expected OPTIMAL status, got {res.status}"

    total = res.jet_liters + res.saf_liters
    assert 0 <= res.jet_liters <= data.jet_capacity_liters + 1e-6, (
        f"Jet-A1 liters ({res.jet_liters:.2f}) violates tank bounds [0, {data.jet_capacity_liters}]."
    )
    assert 0 <= res.saf_liters <= data.saf_capacity_liters + 1e-6, (
        f"SAF liters ({res.saf_liters:.2f}) violates tank bounds [0, {data.saf_capacity_liters}]."
    )
    assert total >= data.min_total_liters - 1e-6, (
        f"Total fuel {total:.2f} < required uplift {data.min_total_liters:.2f}."
    )
    assert res.saf_liters >= data.min_saf_ratio * total - 1e-6, (
        f"SAF blend ratio {res.saf_liters / max(total, 1e-9):.4f} < mandate {data.min_saf_ratio:.4f}."
    )
    co2 = res.jet_liters * data.jet_co2_kg_per_liter + res.saf_liters * data.saf_co2_kg_per_liter
    assert co2 <= data.max_co2_kg + 1e-5, (
        f"CO2 emissions {co2:.2f} kg exceed cap {data.max_co2_kg:.2f} kg."
    )
    assert res.total_co2_kg == pytest.approx(co2, abs=1e-2)


def test_default_fuel_blend_optimal():
    solve_fuel_blend = load_solver("01")
    _validate_blend(DEFAULT_DATA)
    res = solve_fuel_blend(DEFAULT_DATA)
    assert res.saf_liters == pytest.approx(20_000.0, abs=1e-2)
    assert res.jet_liters == pytest.approx(80_000.0, abs=1e-2)
    assert res.total_cost == pytest.approx(110_000.0, abs=1e-2)


def test_tight_co2_cap_shifts_corner():
    solve_fuel_blend = load_solver("01")
    _validate_blend(TIGHT_CO2_DATA)
    res = solve_fuel_blend(TIGHT_CO2_DATA)
    # 252000 - 1.92 * saf = 195000 => saf = 29687.5
    assert res.saf_liters == pytest.approx(29_687.5, abs=1e-2)
    assert res.jet_liters == pytest.approx(70_312.5, abs=1e-2)
    expected_cost = 70_312.5 * 0.85 + 29_687.5 * 2.10
    assert res.total_cost == pytest.approx(expected_cost, abs=1e-1)
