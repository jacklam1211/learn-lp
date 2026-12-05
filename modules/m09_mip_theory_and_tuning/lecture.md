# Module 09 — MIP Theory, LP Relaxations, `IntVar` & Symmetry Breaking

## 1. How MIP Solvers Actually Work: Branch-and-Bound
In Modules 04–08 you built Mixed-Integer Linear Programs (MILPs/MIPs) using **PySCIPOpt**. Under the hood, **SCIP** and **Gurobi** solve every MIP using **Branch-and-Bound** combined with **Cutting Planes**:

1. **LP Relaxation**: Drop all integer/binary requirements ($x \in \{0, 1\} \to x \in [0, 1]$) and solve the continuous LP. Its objective gives the **Best Bound ($LB$ for minimization)**—no integer solution can ever be cheaper.
2. **Branching**: Pick a fractional variable (e.g., $y_{\text{JFK}} = 0.75$) and split into two subproblems: $y_{\text{JFK}} = 0$ and $y_{\text{JFK}} = 1$.
3. **Incumbent ($UB$) & Pruning**: Any integer-feasible leaf updates the best known solution ($UB$). Any branch whose LP relaxation bound $\ge UB$ is **pruned** immediately.
4. **MIP Gap**: Search stops when $\text{Gap} = \frac{|UB - LB|}{\max(1, |UB|)} \le \text{MIPGap}$.

---

## 2. Weak Aggregated Big-M vs. Tight Disaggregated Formulations

Consider assigning 6 aircraft $a \in A$ to maintenance bases $b \in B$ (fixed opening cost $F_b$, capacity $C_b = 4$, assignment cost $c_{a,b}$):

- **Weak (Aggregated) Linking**:
  $$\sum_{a \in A} x_{a, b} \le C_b \, y_b \qquad \forall b \in B$$
  In the LP relaxation, assigning $3$ aircraft to `B_JFK` lets the solver set $y_{\text{JFK}} = \frac{3}{4} = 0.75$, paying only $75\%$ of the fixed hangar cost! That produces a loose lower bound (**32.4% LP gap**) and forces Branch-and-Bound to explore extra nodes.

- **Tight (Disaggregated) Linking**:
  $$x_{a, b} \le y_b \qquad \forall a \in A, \, b \in B \qquad \text{and} \qquad \sum_{a \in A} x_{a, b} \le C_b \, y_b$$
  Now assigning even *one* aircraft ($x_{a,b} = 1$) forces $y_b \ge 1$ directly in the root LP relaxation—shrinking the root integrality gap from **32.4% down to 6.3%**!

---

## 3. General Integer Variables (`vtype="I"`) & Symmetry Breaking

Not every integer variable is binary (`vtype="B"`). When modeling **integer overtime hours**, spare parts, or crew counts, use `model.addVar(..., vtype="I", lb=..., ub=...)`.

### The Symmetry Trap
Suppose 4 **identical** maintenance teams $k \in \{0, 1, 2, 3\}$ can work regular shift ($R$ hours) plus integer overtime $o_k \in \{0, \dots, O_{\max}\}$:
$$\sum_{t \in T} d_t \, w_{t, k} \le R \, z_k + o_k, \qquad o_k \le O_{\max} \, z_k$$
Without ordering, `{Team 0: 7h, Team 1: 7h, Team 2: 9h}` and `{Team 2: 7h, Team 3: 7h, Team 0: 9h}` have the exact same cost—creating **$K! = 24$ identical clones** in the Branch-and-Bound tree!

**Symmetry-Breaking Constraints** enforce one canonical ordering:
$$z_k \ge z_{k+1} \quad \text{and} \quad \sum_{t} d_t \, w_{t, k} \ge \sum_{t} d_t \, w_{t, k+1} \qquad \forall k < K - 1$$

---

## 4. Production Gurobi (`gurobipy`) MIP Tuning Guide

| Concept | PySCIPOpt | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Integer variable | `model.addVar("o", vtype="I", lb=0, ub=cap)` | `m.addVar(lb=0, ub=cap, vtype=GRB.INTEGER)` |
| B&B node count | `model.getNNodes()` | `m.NodeCount` |
| Gap tolerance | `model.setParam("limits/gap", 0.01)` | `m.Params.MIPGap = 0.01` |
| Search focus | `model.setEmphasis(...)` | `m.Params.MIPFocus = 1` (feas) / `2` (bound) |
| Symmetry detection | Built into SCIP presolve | `m.Params.Symmetry = 2` (aggressive) |
| Cutting planes | Automatic Gomory/MIR cuts | `m.Params.Cuts = 2` |
| Indicator constraint | `model.addConsIndicator(...)` | `m.addGenConstrIndicator(y, True, ...)` |

---

## 5. Exercise Instructions
Implement both functions in `modules/m09_mip_theory_and_tuning/exercise.py`:
1. `compare_relaxation_tightness(data: MaintenanceBaseData) -> RelaxationComparisonResult`
2. `solve_crew_shift_allocation(data: CrewShiftData, break_symmetry: bool = True) -> CrewShiftResult`

Run:
```bash
poetry run check 09
poetry run plot 09
```
