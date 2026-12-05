"""Module 01 Exercise: Aviation Fuel Blend LP with OR-Tools GLOP."""

from __future__ import annotations

from ortools.linear_solver import pywraplp

from modules.m01_lp_foundations.data import FuelBlendData, FuelBlendResult


def solve_fuel_blend(data: FuelBlendData) -> FuelBlendResult:
    """Solve the Jet-A1 vs SAF blending LP using GLOP.

    TODO:
    1. Create a GLOP solver: pywraplp.Solver.CreateSolver("GLOP")
    2. Define continuous variables jet_liters in [0, data.jet_capacity_liters]
       and saf_liters in [0, data.saf_capacity_liters].
    3. Add linear constraints for:
       - total fuel uplift >= data.min_total_liters
       - linearized SAF blend mandate: saf >= data.min_saf_ratio * (jet + saf)
       - total CO2 emissions <= data.max_co2_kg
    4. Minimize total fuel cost and return FuelBlendResult with status="OPTIMAL"
       when status == pywraplp.Solver.OPTIMAL.
    """
    raise NotImplementedError("Implement solve_fuel_blend in modules/m01_lp_foundations/exercise.py")
