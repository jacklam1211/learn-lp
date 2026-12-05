# Module 05 — Time-Space & Connection Networks for Flight Schedules

## 1. Intuition: Why Static Networks Are Not Enough
In Module 03, aircraft only moved across space (`JFK -> ORD`). In real flight scheduling, **time matters**:
- Tail `N101` cannot fly `ORD -> LAX` at `07:30` if its inbound leg arrives at `ORD` at `09:00`.
- Even if it arrives at `09:00`, it needs at least $\tau_{\min} = 45$ minutes on the ground (**minimum turnaround time**) for deplaning, refueling, cleaning, and boarding.

---

## 2. The Connection-Network Formulation (Flight-Arc DAG)
Each aircraft tail $t \in T$ starts the day at `start_airport[t]` and traces a valid sequence of flights:

```text
START[t] --(s[t, i])--> Flight i --(y[t, i, j])--> Flight j --(e[t, j])--> END[t]
```

A connection $i \to j$ is **feasible** if and only if:
1. **Spatial continuity**: $\text{dest}(i) = \text{origin}(j)$
2. **Turnaround timing**: $\text{dep}(j) \ge \text{arr}(i) + \tau_{\min}$

### Why Are Subtours Impossible Here?
Because every flight has positive duration ($\text{arr}(i) > \text{dep}(i)$) and $\tau_{\min} \ge 0$, every connection $i \to j$ moves strictly forward in time: $\text{dep}(j) > \text{dep}(i)$. Thus the connection graph is a **Directed Acyclic Graph (DAG)**—cycles cannot exist!

---

## 3. Formal Formulation

For each tail $t \in T$:
- $s_{t, f} \in \{0, 1\}$: $1$ if $f$ is tail $t$'s first flight (only if $\text{origin}(f) = \text{start\_airport}[t]$).
- $y_{t, i, j} \in \{0, 1\}$: $1$ if tail $t$ flies $i$ immediately followed by $j$ (only for feasible $(i, j)$).
- $e_{t, f} \in \{0, 1\}$: $1$ if $f$ is tail $t$'s last flight.

**Objective**:
$$\min \sum_{t \in T, \, f \in F} c_{t, f} \left( s_{t, f} + \sum_{i \to f} y_{t, i, f} \right)$$

**Subject to**:
1. **Exact flight coverage**:
   $$\sum_{t \in T} \left( s_{t, f} + \sum_{i \to f} y_{t, i, f} \right) = 1 \qquad \forall f \in F$$
2. **Per-tail flow conservation at every flight $f$**:
   $$s_{t, f} + \sum_{i \to f} y_{t, i, f} = e_{t, f} + \sum_{f \to j} y_{t, f, j} \qquad \forall t \in T, \, f \in F$$
3. **At most one route start per tail**:
   $$\sum_{f : \text{origin}(f) = \text{start\_airport}[t]} s_{t, f} \le 1 \qquad \forall t \in T$$

---

## 4. OR-Tools (`pywraplp`) ↔ Gurobi (`gurobipy`) Mapping

| Concept | OR-Tools `pywraplp` (SCIP) | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Feasible arc list | `conns = [(i, j) for ...]` | `arcs = gp.tuplelist(conns)` |
| Connection vars | `y[(t, i, j)] = solver.BoolVar(...)` | `y = model.addVars(T, arcs, vtype=GRB.BINARY)` |
| Outgoing filter | `[j for (ii, j) in conns if ii == f]` | `arcs.select(f, "*")` |
| Incoming filter | `[i for (i, jj) in conns if jj == f]` | `arcs.select("*", f)` |

---

## 5. Exercise Instructions
Implement `solve_tail_assignment(data: TailScheduleData) -> TailScheduleResult` in `modules/m05_time_space_schedules/exercise.py`.

Run:
```bash
poetry run check 05
poetry run plot 05
```
