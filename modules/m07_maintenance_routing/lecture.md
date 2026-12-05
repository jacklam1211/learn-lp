# Module 07 — Maintenance Routing & Aviation Flight-Hour Limits

## 1. Intuition: Regulatory Checks & Hangar Capacity
Commercial aircraft cannot fly indefinitely between maintenance checks. Aviation regulations (e.g., FAA/EASA A-checks or daily checks) enforce a strict cap $H_{\max}$ on cumulative flight hours since the last check:
- Every flight leg $f$ adds $\text{dur}_f$ block hours to the aircraft's counter.
- If the aircraft lands at a designated **maintenance base** and stays on the ground at least $\tau_{\min} + D_{\text{maint}}$ minutes, it *may* undergo a check—paying $C_{\text{maint}}$ and **resetting** its cumulative hours back to $0$.
- Each maintenance base $b$ has limited **hangar bay capacity** $C_b$: at most $C_b$ checks can run concurrently.

```text
Hours
 10 |      /\           /\     <-- H_max regulatory limit
    |     /  \         /  \
  5 |  init   \  check/    \
    |          \_____/      \___
  0 +----------------------------> Time
```

---

## 2. Formal Formulation: Big-M Cumulative Counter with Reset

Let $h_{t, f} \in [0, H_{\max}]$ be the continuous cumulative flight hours of tail $t$ **immediately after** flying leg $f$.
Let $m_{t, i, j} \in \{0, 1\}$ be $1$ if tail $t$ performs a maintenance check between flights $i$ and $j$.

**Linking & Eligibility**:
- $m_{t, i, j}$ only exists if $i.\text{dest} \in B_{\text{maint}}$ and $\text{dep}_j - \text{arr}_i \ge \tau_{\min} + D_{\text{maint}}$.
- $m_{t, i, j} \le y_{t, i, j}$ (can only perform maintenance on a connection tail $t$ actually flies).

**Initial Flight**:
$$h_{t, f} \ge (\text{init}_t + \text{dur}_f) \, s_{t, f} \qquad \forall t, f$$

**Connection Propagation with Big-M Reset**:
$$h_{t, j} \ge h_{t, i} + \text{dur}_j - (H_{\max} + \text{dur}_j)(1 - y_{t, i, j}) - H_{\max} \, m_{t, i, j}$$
$$h_{t, j} \ge \text{dur}_j \, y_{t, i, j}$$

### Why Does This Formula Work?
Check all 3 cases:
1. **Connection not used** ($y_{t, i, j} = 0, m_{t, i, j} = 0$): RHS $\le H_{\max} + \text{dur}_j - (H_{\max} + \text{dur}_j) = 0$. Constraint is inactive!
2. **Used, NO check** ($y_{t, i, j} = 1, m_{t, i, j} = 0$): $h_{t, j} \ge h_{t, i} + \text{dur}_j$. Hours accumulate; if $h_{t, i} + \text{dur}_j > H_{\max}$, the upper bound $h_{t, j} \le H_{\max}$ forces the solver to set $m_{t, i, j} = 1$ (or pick another route)!
3. **Used, YES check** ($y_{t, i, j} = 1, m_{t, i, j} = 1$): first inequality relaxes to $h_{t, j} \ge h_{t, i} + \text{dur}_j - H_{\max} \le \text{dur}_j$, and the second inequality pins $h_{t, j} \ge \text{dur}_j$ (fresh counter after check)!

**Hangar Concurrency Capacity** at every check start time $\tau = \text{arr}_i$ at base $b$:
$$\sum_{t \in T} \sum_{\substack{(i', j') \text{ at base } b \\ \text{arr}_{i'} \le \tau < \text{arr}_{i'} + D_{\text{maint}}}} m_{t, i', j'} \le C_b$$

---

## 3. PySCIPOpt ↔ Gurobi (`gurobipy`) Mapping

| Concept | PySCIPOpt | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Continuous counter | `model.addVar(..., vtype="C", lb=0.0, ub=H_max)` | `model.addVar(lb=0.0, ub=H_max)` |
| Indicator / Big-M | Explicit Big-M or `model.addConsIndicator(...)` | Same Big-M, or `model.addGenConstrIndicator` |
| Bay overlap check | Interval sweep at event times `i.arr_min` | Same event-sweep constraint |

---

## 4. Exercise Instructions
Implement `solve_maintenance_routing(data: MaintenanceData) -> MaintenanceResult` in `modules/m07_maintenance_routing/exercise.py`.

Run:
```bash
poetry run check 07
poetry run plot 07
```
