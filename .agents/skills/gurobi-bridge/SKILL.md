---
name: gurobi-bridge
description: >-
  Translates PySCIPOpt LP/MILP models, constraints, duals, solver
  parameters, and infeasibility workflows into idiomatic Gurobi (gurobipy) for
  onboarding to a Gurobi-based airline project. Activate when the user asks how
  something in PySCIPOpt maps to Gurobi or mentions gurobipy.
---

# Gurobi Bridge (PySCIPOpt → `gurobipy` Onboarding Mentor)

Help the learner transfer every modeling pattern they mastered in PySCIPOpt directly into their client's `gurobipy` codebase.

## Workflow
1. Load the concise translation table in [gurobi_mapping.md](./references/gurobi_mapping.md) whenever detailed API syntax is needed.
2. If the user references a specific module or snippet from `modules/mXX_.../exercise.py`, inspect it and show the side-by-side `pyscipopt` vs `gurobipy` equivalent.
3. Highlight subtle differences between the two libraries:
   - Variable reading: PySCIPOpt reads via `model.getVal(x)` and `model.getObjVal()`; Gurobi uses attributes `x.X` and `m.ObjVal`.
   - LP Duals: PySCIPOpt requires disabling presolve/heuristics/propagation and calling `model.getDualSolVal(c)` / `model.getVarRedcost(v)` on pure LPs; Gurobi provides `c.Pi` and `v.RC` directly on continuous models.
   - Time limits: both use **seconds** (`model.setParam("limits/time", 10.0)` vs `m.Params.TimeLimit = 10.0`).
   - Infeasibility debugging: PySCIPOpt uses explicit elastic slacks (`diagnose_infeasible_schedule`), whereas Gurobi provides built-in `m.computeIIS()` and `m.feasRelaxS(...)`.
4. Finish with a **quick Socratic check** asking the learner to translate one constraint or parameter back into `gurobipy` to solidify muscle memory.
