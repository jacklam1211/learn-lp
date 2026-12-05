"""Dynamic loader switching between student exercises and reference solutions."""

from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class ModuleSpec:
    module_id: str
    package: str
    solution_module: str
    solver_fn: str
    title: str


MODULES: dict[str, ModuleSpec] = {
    "01": ModuleSpec("01", "m01_lp_foundations", "m01_solution", "solve_fuel_blend", "LP Foundations & Geometry"),
    "02": ModuleSpec("02", "m02_sensitivity_soft_constraints", "m02_solution", "solve_slot_allocation", "Duality, Sensitivity & Soft Constraints"),
    "03": ModuleSpec("03", "m03_network_flow", "m03_solution", "solve_ferry_flow", "Network Flow & Conservation"),
    "04": ModuleSpec("04", "m04_milp_linearization", "m04_solution", "solve_fleet_and_hangar", "MILP, Big-M & Linearization"),
    "05": ModuleSpec("05", "m05_time_space_schedules", "m05_solution", "solve_tail_assignment", "Time-Space Flight Schedules"),
    "06": ModuleSpec("06", "m06_schedule_retiming", "m06_solution", "solve_schedule_retiming", "Schedule Retiming, Swaps & Restrictions"),
    "07": ModuleSpec("07", "m07_maintenance_routing", "m07_solution", "solve_maintenance_routing", "Maintenance Routing & Flight-Hour Reset"),
    "08": ModuleSpec("08", "m08_capstone_optimizer", "m08_solution", "solve_integrated_schedule", "Integrated Flight & Maintenance Capstone"),
    "09": ModuleSpec("09", "m09_mip_theory_and_tuning", "m09_solution", "compare_relaxation_tightness", "MIP Theory, LP Relaxations & Symmetry Breaking"),
}


def normalize_module_id(raw: str) -> str:
    """Normalize '1', '01', 'm01', or 'm01_lp_foundations' -> '01'."""
    cleaned = raw.strip().lower()
    if cleaned.startswith("m"):
        cleaned = cleaned[1:]
    prefix = cleaned.split("_", 1)[0]
    if prefix.isdigit():
        num = prefix.zfill(2)
        if num in MODULES:
            return num
    raise ValueError(f"Unknown module '{raw}'. Expected one of: {', '.join(MODULES)} or 'all'.")


def use_solutions() -> bool:
    return os.environ.get("LEARN_LP_USE_SOLUTIONS", "0") == "1"


def load_solver(module_id: str, fn_name: str | None = None) -> Callable[..., Any]:
    """Load the target solver function from solutions/ or modules/<pkg>/exercise.py."""
    mid = normalize_module_id(module_id)
    spec = MODULES[mid]
    target_fn = fn_name or spec.solver_fn
    mod_path = f"solutions.{spec.solution_module}" if use_solutions() else f"modules.{spec.package}.exercise"
    module = importlib.import_module(mod_path)
    return getattr(module, target_fn)


def load_data_module(module_id: str) -> Any:
    """Import modules.<package>.data for a given module ID."""
    mid = normalize_module_id(module_id)
    spec = MODULES[mid]
    return importlib.import_module(f"modules.{spec.package}.data")
