# Module 02 — Duality, Sensitivity & Soft Constraints

## 1. Intuition: Why Hard Constraints Break Real Schedules
In real airline schedule optimization, demand often exceeds runway or gate capacity during peak hours. If you write:
$$\text{allocated}_b = \text{demand}_b \quad \text{AND} \quad \text{allocated}_b \le \text{cap}_b$$
when $\text{demand}_b > \text{cap}_b$, the solver returns **`infeasible`**—and gives you no schedule at all!

Instead, production airline models use **soft constraints (elastic variables / slack variables)** with explicit business penalties:
- You *want* to serve all demand $D_b$.
- Whatever you cannot serve goes into a **shortfall** variable $s_b \ge 0$, penalized at $p_b$ dollars per unserved flight.

---

## 2. Formal Formulation: Hub Runway Slot Allocation

For each time bank $b \in B$ (e.g., `PEAK_AM`, `MIDDAY`, `PEAK_PM`):
- $x_b \ge 0$: flights allocated to bank $b$
- $s_b \ge 0$: unserved flight demand (shortfall) in bank $b$

**Objective** (minimize operating cost + shortfall penalty):
$$\min \sum_{b \in B} \left( c_b \, x_b + p_b \, s_b \right)$$

**Subject to**:
1. **Demand balance (softened by $s_b$)**:
   $$x_b + s_b = D_b \qquad \forall b \in B$$
2. **Hard bank runway capacity**:
   $$x_b \le C_b \qquad \forall b \in B$$
3. **Global daily hub ATC / turnaround cap**:
   $$\sum_{b \in B} x_b \le C_{\text{total}}$$

---

## 3. Sensitivity Analysis: Shadow Prices & Reduced Costs

Because this is a pure **LP** (all continuous variables `vtype="C"`), every constraint has a **Dual Value (Shadow Price)** $\pi_i$:
> **Shadow Price ($\pi_i$)**: How much the optimal objective changes if the right-hand side $b_i$ increases by $+1$ unit (while keeping the same basis).

- In a **minimization** problem with $\le C_b$:
  - If a slot cap $x_b \le C_b$ is **not binding** ($x_b < C_b$), extra runway capacity has zero marginal value: $\pi_b = 0$.
  - If $x_b \le C_b$ is **binding** ($x_b = C_b$) and raising $C_b$ by $1$ saves $\$490$ in total cost, `model.getDualSolVal(c)` reports `-490.0` (the objective goes *down* by $490$).
- **Reduced Cost** (`model.getVarRedcost(v)`): how much a variable's objective coefficient would have to improve before a zero-valued variable enters the basis.

> **PySCIPOpt Presolve Note**: Because SCIP is a MIP-first solver, its presolver simplifies/aggregates LP rows by default. When extracting LP duals in PySCIPOpt, always turn off presolve, heuristics, and propagation (`setPresolve(OFF)`, `setHeuristics(OFF)`, `disablePropagation()`), and use `model.getDualSolVal(c)` (which handles both single-variable and multi-variable constraints).
>
> **Important MILP Caveat**: Shadow prices and reduced costs only exist for pure **LPs**, not MILPs, because integer jumps destroy smooth marginal derivatives!

---

## 4. PySCIPOpt ↔ Gurobi (`gurobipy`) Mapping

| Concept | PySCIPOpt (pure LP, presolve off) | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Keep constraint ref | `c = model.addCons(x[b] <= cap, name=f"cap_{b}")` | `c = model.addConstr(x[b] <= cap, name=f"cap_{b}")` |
| Shadow price (dual) | `model.getDualSolVal(c)` | `c.Pi` |
| Reduced cost | `model.getVarRedcost(x[b])` | `x[b].RC` |
| Constraint slack | `cap - model.getVal(x[b])` | `c.Slack` |

---

## 5. Exercise Instructions
Implement `solve_slot_allocation(data: SlotData) -> SlotResult` in `modules/m02_sensitivity_soft_constraints/exercise.py`:
- Build the LP with presolve/heuristics/propagation disabled,
- Store references to each bank capacity constraint and the global cap constraint,
- Extract `model.getDualSolVal(...)` for `slot_shadow_prices` and `global_cap_shadow_price`, and `model.getVarRedcost(...)` for `shortfall_reduced_costs`.

Run:
```bash
poetry run check 02
poetry run plot 02
```
