"""Reference solution for Module 01: Aviation Fuel Blend LP."""

from __future__ import annotations

from pyscipopt import Model

from modules.m01_lp_foundations.data import FuelBlendData, FuelBlendResult


def solve_fuel_blend(data: FuelBlendData) -> FuelBlendResult:
    model = Model("fuel_blend")
    model.hideOutput()

    jet = model.addVar("jet_liters", vtype="C", lb=0.0, ub=data.jet_capacity_liters)
    saf = model.addVar("saf_liters", vtype="C", lb=0.0, ub=data.saf_capacity_liters)

    model.addCons(jet + saf >= data.min_total_liters, name="min_total_uplift")
    model.addCons((1.0 - data.min_saf_ratio) * saf - data.min_saf_ratio * jet >= 0.0, name="min_saf_blend")
    model.addCons(
        data.jet_co2_kg_per_liter * jet + data.saf_co2_kg_per_liter * saf <= data.max_co2_kg,
        name="co2_cap",
    )

    model.setObjective(data.jet_cost_per_liter * jet + data.saf_cost_per_liter * saf, "minimize")
    model.optimize()
    if model.getStatus() != "optimal":
        return FuelBlendResult(status="INFEASIBLE", jet_liters=0.0, saf_liters=0.0, total_cost=0.0, total_co2_kg=0.0)

    jet_val = model.getVal(jet)
    saf_val = model.getVal(saf)
    co2_val = jet_val * data.jet_co2_kg_per_liter + saf_val * data.saf_co2_kg_per_liter
    return FuelBlendResult(
        status="OPTIMAL",
        jet_liters=jet_val,
        saf_liters=saf_val,
        total_cost=model.getObjVal(),
        total_co2_kg=co2_val,
    )
