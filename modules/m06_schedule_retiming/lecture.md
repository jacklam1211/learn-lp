# Module 06 — Schedule Retiming, Tail Swaps & Restrictions

## 1. Intuition: Optimizing an Existing Airline Schedule
Airlines rarely design a flight schedule from scratch. Usually you inherit a **baseline schedule**—each flight already has a planned departure time and a baseline aircraft tail—and your optimizer tries to **reduce total cost** without breaking operational rules:
1. **Retiming Windows**: Shift a flight's departure by $\Delta \in \{-30, 0, +30, +60\}$ minutes (paying a passenger/slot retiming penalty) to unlock a tighter turnaround or cheaper tail connection.
2. **Tail Swaps**: Reassign a flight from its baseline tail to a cheaper or better-positioned tail (paying a small operational swap penalty).
3. **Optional Cancellation**: As a last resort, cancel a flight for a high penalty $P_{\text{cancel}}$ (preventing infeasibility during disruptions).
4. **Aviation Restrictions**:
   - **Compatibility**: Certain tails cannot fly certain flights (ETOPS, range, runway performance).
   - **Airport Curfews**: Neither departure nor arrival may fall inside an airport's curfew interval $[C_{\text{start}}, C_{\text{end}})$.

---

## 2. Modeling Technique: Time-Window Flight Copies

Instead of making departure time a continuous variable with nonlinear `if`/`max` turnaround checks, we **discretize** each flight $f$ into candidate **retiming copies** $(f, \delta)$ where $\delta \in \Delta_f$:
- Copy $(f, \delta)$ has fixed shifted times:
  $$\text{dep}_{f,\delta} = \text{dep}_f + \delta, \qquad \text{arr}_{f,\delta} = \text{arr}_f + \delta$$
- Any copy whose departure or arrival falls inside an airport curfew is pruned up front!
- Two flight copies $(i, \delta_i)$ and $(j, \delta_j)$ can connect on the same tail iff:
  $$\text{dest}(i) = \text{origin}(j) \quad \text{AND} \quad \text{dep}_{j, \delta_j} \ge \text{arr}_{i, \delta_i} + \tau_{\min}$$

### Exact Coverage with Cancellation Option
For each flight $f \in F$, let $z_f \in \{0, 1\}$ be $1$ if flight $f$ is cancelled:
$$\sum_{t \in T} \sum_{\delta \in \Delta_f} \text{flow\_in}(t, f, \delta) + z_f = 1 \qquad \forall f \in F$$
Exactly **one** retiming copy on **one** tail is flown, OR the flight is cancelled.

---

## 3. OR-Tools (`pywraplp`) ↔ Gurobi (`gurobipy`) Mapping

| Concept | OR-Tools `pywraplp` (SCIP) | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Copy node key | `(flight_id, shift_min)` tuple | Same Python tuple key in `tuplelist` |
| Prune curfew | Skip copy in comprehension | `if not in_curfew(f, shift)` |
| Cancel variable | `z[fid] = solver.BoolVar(...)` | `z = model.addVars(F, vtype=GRB.BINARY)` |
| Swap penalty | Add `swap_pen` if `t != f.base_tail` | Same coefficient in `setObjective` |

---

## 4. Exercise Instructions
Implement `solve_schedule_retiming(data: RetimingData) -> RetimingResult` in `modules/m06_schedule_retiming/exercise.py`.

Run:
```bash
poetry run check 06
poetry run plot 06
```
