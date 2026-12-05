---
name: gurobi-bridge
description: >-
  Translates OR-Tools pywraplp LP/MILP models, constraints, duals, solver
  parameters, and infeasibility workflows into idiomatic Gurobi (gurobipy) for
  onboarding to a Gurobi-based airline project. Activate when the user asks how
  something in OR-Tools maps to Gurobi or mentions gurobipy.
---

# Gurobi Bridge (OR-Tools → `gurobipy` Onboarding Mentor)

Help the learner transfer every modeling pattern they mastered in OR-Tools `pywraplp` directly into their client's `gurobipy` codebase.

## Workflow
1. Load the concise translation table in [gurobi_mapping.md](./references/gurobi_mapping.md) whenever detailed API syntax is needed.
2. If the user references a specific module or snippet from `modules/mXX_.../exercise.py`, inspect it and show the side-by-side `pywraplp` vs `gurobipy` equivalent.
3. Highlight subtle semantic traps between the two libraries:
   - Time limits: OR-Tools uses **milliseconds** (`SetTimeLimit(10000)`); Gurobi uses **seconds** (`m.Params.TimeLimit = 10.0`).
   - Duals & Reduced Costs: only valid on pure LPs (`GLOP` / continuous Gurobi `Model`), unavailable once integer/binary variables exist.
   - Infeasibility debugging: OR-Tools requires explicit elastic slacks (`diagnose_infeasible_schedule`), whereas Gurobi provides built-in `m.computeIIS()` and `m.feasRelaxS(...)`.
4. Finish with a **quick Socratic check** asking the learner to translate one constraint or parameter back into `gurobipy` to solidify muscle memory.
