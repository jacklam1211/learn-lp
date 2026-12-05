"""Diagnostic tests for Module 03: Network Flow & Conservation."""

from __future__ import annotations

import pytest

from learn_lp.loader import load_solver
from modules.m03_network_flow.data import DEFAULT_DATA


def test_ferry_flow_conservation_and_cost():
    solve_ferry_flow = load_solver("03")
    res = solve_ferry_flow(DEFAULT_DATA)
    assert res.status == "OPTIMAL"

    # Check arc bounds individually
    for arc in DEFAULT_DATA.arcs:
        flow = res.flows[(arc.origin, arc.dest)]
        assert -1e-6 <= flow <= arc.capacity + 1e-6, (
            f"Arc {arc.origin}->{arc.dest} flow ({flow:.2f}) violates [0, {arc.capacity}]."
        )

    # Check flow conservation per airport
    for airport in DEFAULT_DATA.airports:
        outflow = sum(res.flows[(a.origin, a.dest)] for a in DEFAULT_DATA.arcs if a.origin == airport)
        inflow = sum(res.flows[(a.origin, a.dest)] for a in DEFAULT_DATA.arcs if a.dest == airport)
        net = outflow - inflow
        expected = DEFAULT_DATA.net_supply[airport]
        assert net == pytest.approx(expected, abs=1e-5), (
            f"Flow conservation failed at {airport}: outflow({outflow:.2f}) - inflow({inflow:.2f}) "
            f"= {net:.2f}, expected net_supply={expected:.2f}."
        )

    assert res.total_cost == pytest.approx(4710.0, abs=1e-2)
    assert res.flows[("JFK", "ORD")] == pytest.approx(2.0, abs=1e-4)
    assert res.flows[("JFK", "ATL")] == pytest.approx(1.0, abs=1e-4)
    assert res.flows[("ORD", "LAX")] == pytest.approx(2.0, abs=1e-4)
    assert res.flows[("ATL", "DFW")] == pytest.approx(2.0, abs=1e-4)
    assert res.flows[("ATL", "LAX")] == pytest.approx(1.0, abs=1e-4)
