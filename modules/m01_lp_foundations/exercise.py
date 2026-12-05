"""Module 01 Exercise: Aviation Fuel Blend LP with PySCIPOpt."""

from __future__ import annotations

from pyscipopt import Model

from modules.m01_lp_foundations.data import FuelBlendData, FuelBlendResult


def solve_fuel_blend(data: FuelBlendData) -> FuelBlendResult:
    """Solve the Jet-A1 vs SAF blending LP using PySCIPOpt.

    TODO:
    1. Create a PySCIPOpt model: model = Model("fuel_blend"); model.hideOutput()
    2. Define continuous variables (vtype="C"):
       - jet_liters in [0, data.jet_capacity_liters]
       - saf_liters in [0, data.saf_capacity_liters]
    3. Add linear constraints with model.addCons(...):
       - total fuel uplift >= data.min_total_liters
       - linearized SAF blend mandate: saf >= data.min_saf_ratio * (jet + saf)
       - total CO2 emissions <= data.max_co2_kg
    4. Call model.setObjective(..., "minimize") and model.optimize().
    5. When model.getStatus() == "optimal", return FuelBlendResult with status="OPTIMAL".
    """
    raise NotImplementedError("Implement solve_fuel_blend in modules/m01_lp_foundations/exercise.py")
