"""Datasets and result structures for Module 01: Aviation Fuel Blend LP."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FuelBlendData:
    min_total_liters: float
    min_saf_ratio: float
    jet_cost_per_liter: float
    saf_cost_per_liter: float
    jet_co2_kg_per_liter: float
    saf_co2_kg_per_liter: float
    max_co2_kg: float
    jet_capacity_liters: float
    saf_capacity_liters: float


@dataclass(frozen=True)
class FuelBlendResult:
    status: str
    jet_liters: float
    saf_liters: float
    total_cost: float
    total_co2_kg: float


DEFAULT_DATA = FuelBlendData(
    min_total_liters=100_000.0,
    min_saf_ratio=0.20,
    jet_cost_per_liter=0.85,
    saf_cost_per_liter=2.10,
    jet_co2_kg_per_liter=2.52,
    saf_co2_kg_per_liter=0.60,
    max_co2_kg=215_000.0,
    jet_capacity_liters=95_000.0,
    saf_capacity_liters=45_000.0,
)

TIGHT_CO2_DATA = FuelBlendData(
    min_total_liters=100_000.0,
    min_saf_ratio=0.20,
    jet_cost_per_liter=0.85,
    saf_cost_per_liter=2.10,
    jet_co2_kg_per_liter=2.52,
    saf_co2_kg_per_liter=0.60,
    max_co2_kg=195_000.0,
    jet_capacity_liters=95_000.0,
    saf_capacity_liters=45_000.0,
)
