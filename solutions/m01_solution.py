"""Reference solution for Module 01: Aviation Fuel Blend LP."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m01_lp_foundations.data import FuelBlendData, FuelBlendResult


def solve_fuel_blend(data: FuelBlendData) -> FuelBlendResult:
    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("GLOP solver unavailable.")

    jet = solver.NumVar(0.0, data.jet_capacity_liters, "jet_liters")
    saf = solver.NumVar(0.0, data.saf_capacity_liters, "saf_liters")

    solver.Add(jet + saf >= data.min_total_liters, "min_total_uplift")
    solver.Add((1.0 - data.min_saf_ratio) * saf - data.min_saf_ratio * jet >= 0.0, "min_saf_blend")
    solver.Add(
        data.jet_co2_kg_per_liter * jet + data.saf_co2_kg_per_liter * saf <= data.max_co2_kg,
        "co2_cap",
    )

    solver.Minimize(data.jet_cost_per_liter * jet + data.saf_cost_per_liter * saf)
    status = solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        return FuelBlendResult(status="INFEASIBLE", jet_liters=0.0, saf_liters=0.0, total_cost=0.0, total_co2_kg=0.0)

    jet_val = jet.solution_value()
    saf_val = saf.solution_value()
    co2_val = jet_val * data.jet_co2_kg_per_liter + saf_val * data.saf_co2_kg_per_liter
    return FuelBlendResult(
        status="OPTIMAL",
        jet_liters=jet_val,
        saf_liters=saf_val,
        total_cost=solver.Objective().Value(),
        total_co2_kg=co2_val,
    )
