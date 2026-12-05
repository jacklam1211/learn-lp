# Module 08 — Capstone: Integrated Flight & Maintenance Schedule Optimizer

## 1. Bringing Everything Together
In this capstone you combine **every concept from Modules 01–07** into a production-style airline schedule optimizer that takes an existing baseline flight & maintenance schedule and minimizes total cost under aviation restrictions:

- **Time-space connection DAG** (Module 05): start, connection, and end arcs with turnaround times.
- **Schedule perturbation** (Module 06): discrete retiming copies, tail swaps, cancellation fallback, airport curfews, and tail compatibility.
- **Maintenance routing** (Module 07): cumulative flight hours with Big-M reset at designated maintenance bases and hangar concurrency limits.
- **Solver engineering**: time limits, MIP optimality gap reporting, and **elastic infeasibility diagnosis** (mirroring Gurobi's `feasRelaxS` / IIS workflow).

---

## 2. Client Onboarding: OR-Tools `pywraplp` ↔ Gurobi `gurobipy` Field Guide

When you jump into your client's Gurobi codebase, use this 1-to-1 translation table:

| Feature | OR-Tools `pywraplp` (SCIP) | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Solver setup | `solver = pywraplp.Solver.CreateSolver("SCIP")` | `m = gp.Model("airline_opt")` |
| Time limit | `solver.SetTimeLimit(10_000)` (ms) | `m.Params.TimeLimit = 10.0` (sec) |
| MIP gap target | `solver.SetSolverSpecificParametersAsString("limits/gap = 0.01")` | `m.Params.MIPGap = 0.01` |
| Read MIP gap | `abs(obj - solver.Objective().BestBound()) / max(1.0, abs(obj))` | `m.MIPGap` |
| Variable dict | `x[k] = solver.BoolVar(name)` | `x = m.addVars(keys, vtype=GRB.BINARY)` |
| Linear sum | `solver.Sum(...)` | `gp.quicksum(...)` or `x.sum(...)` |
| Big-M reset | `h[j] >= h[i] + d - M*(1-y) - H*m` | Same Big-M, or `m.addGenConstrIndicator(y, True, ...)` |
| Warm start | `solver.SetHint(vars, vals)` | `v.Start = val` |
| Infeasibility debug | Elastic slacks (`diagnose_infeasible_schedule`) | `m.computeIIS()` or `m.feasRelaxS(...)` |

---

## 3. Why Elastic Infeasibility Diagnosis Matters
When an airline schedule model returns `INFEASIBLE`, **never guess blindly**. In production:
1. Soften hard rules (`cancel`, `hours_excess`, `hangar_overflow`) with high-penalty elastic variables (Module 02!).
2. Re-solve—now the solver returns an optimal "least-broken" schedule showing **exactly which constraint** conflicted (e.g., *"Tail N404 exceeds 10h by 1.5h on C08"*, or *"ORD hangar overflow by 1 bay at t=600"*).

---

## 4. Exercise Instructions
Open `modules/m08_capstone_optimizer/exercise.py` and implement both:
1. `solve_integrated_schedule(data: CapstoneData, time_limit_ms: int = 10000) -> CapstoneResult`
2. `diagnose_infeasible_schedule(data: CapstoneData) -> InfeasibilityReport`

Run:
```bash
poetry run check 08
poetry run plot 08
```
