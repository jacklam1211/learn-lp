# `learn-lp` — Airline Route, Schedule & Maintenance Optimization with PySCIPOpt

An interactive, university-style Python course designed to onboard developers into **Linear Programming (LP)** and **Mixed-Integer Linear Programming (MILP/MIP)** for **airline flight & maintenance schedule cost optimization** using free **PySCIPOpt (`pyscipopt`)**—whose `Model`, `addVar`, `addCons`, and `quicksum` syntax closely mirrors **Gurobi (`gurobipy`)**.

## Setup (Poetry)

```bash
poetry install
```

> Uses Python `^3.11`, `pyscipopt`, `matplotlib`, and `pytest`.

## How to Study Each Module

Each folder under `modules/` is one lecture + hands-on coding lab:
1. Read `modules/mXX_.../lecture.md` (intuition, LaTeX math, common pitfalls, and `PySCIPOpt` ↔ `gurobipy` table).
2. Inspect `data.py` and complete the `# TODO` tasks in `exercise.py`.
3. Run the diagnostic checker:
   ```bash
   poetry run check 01      # check a single module (01..09)
   poetry run check all     # check the full course
   ```
4. Visualize your LP feasible region, network flow, or flight/maintenance Gantt chart in `outputs/`:
   ```bash
   poetry run plot 01       # generates outputs/m01_fuel_blend.png
   poetry run plot all
   ```

Reference solutions live separately in `solutions/` (you can verify them anytime via `poetry run check all --solutions`).

## Curriculum

| # | Module | Problem Type | Airline Problem |
| :--- | :--- | :--- | :--- |
| 01 | [m01_lp_foundations](modules/m01_lp_foundations/lecture.md) | `PySCIPOpt (LP)` | Jet-A1 vs SAF fuel blending & corner-point optimality |
| 02 | [m02_sensitivity_soft_constraints](modules/m02_sensitivity_soft_constraints/lecture.md) | `PySCIPOpt (LP)` | Runway slot allocation, slack penalties & shadow prices |
| 03 | [m03_network_flow](modules/m03_network_flow/lecture.md) | `PySCIPOpt (LP)` | Empty aircraft ferrying & flow conservation |
| 04 | [m04_milp_linearization](modules/m04_milp_linearization/lecture.md) | `PySCIPOpt (MILP)` | Fleet assignment, curfews & Big-M hangar opening |
| 05 | [m05_time_space_schedules](modules/m05_time_space_schedules/lecture.md) | `PySCIPOpt (MILP)` | Connection-network DAG for daily tail assignment |
| 06 | [m06_schedule_retiming](modules/m06_schedule_retiming/lecture.md) | `PySCIPOpt (MILP)` | Optimizing a baseline schedule via retiming & tail swaps |
| 07 | [m07_maintenance_routing](modules/m07_maintenance_routing/lecture.md) | `PySCIPOpt (MILP)` | Cumulative flight hours, Big-M check resets & hangar bays |
| 08 | [m08_capstone_optimizer](modules/m08_capstone_optimizer/lecture.md) | `PySCIPOpt (MILP)` | Integrated 2-day optimizer, infeasibility diagnosis & Gurobi guide |
| 09 | [m09_mip_theory_and_tuning](modules/m09_mip_theory_and_tuning/lecture.md) | `PySCIPOpt (LP/MILP)` | Branch-and-Bound, tight LP relaxations, `IntVar` & symmetry breaking |

## AI Agent TA Skills (`.agents/skills/`)

Three Socratic-first Antigravity skills are included:
- **`explain-formula`**: Ask *"Why is the SAF blend / Big-M reset written like this?"* for intuition and counterexamples.
- **`lp-tutor`**: Ask *"I'm stuck on Module 06"* to get diagnostic hints without spoiling `solutions/`.
- **`gurobi-bridge`**: Ask *"How do I write Module 07 in Gurobi?"* for idiomatic `gurobipy` translations.
