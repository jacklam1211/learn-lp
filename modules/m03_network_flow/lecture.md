# Module 03 — Network Flow & Flow Conservation

## 1. Intuition: Aircraft Moving Across a Station Graph
Every aircraft routing problem—from ferrying empty planes to full multi-day schedules—is built on **Network Flow**:
- **Nodes ($N$)**: airports (or later, airport-time pairs).
- **Directed Arcs ($A$)**: allowable ferry flights $(u \to v)$ with unit cost $c_{uv}$ and capacity $U_{uv}$.
- **Supply / Demand ($b_i$)**:
  - $b_i > 0$: airport $i$ has surplus aircraft ready to depart.
  - $b_i < 0$: airport $i$ needs aircraft to arrive.
  - $b_i = 0$: transshipment airport (aircraft pass through; none stay).

```text
  [JFK +3] --(2, $420)--> [ORD  0] --(2, $820)--> [LAX -3]
      \                       |                       ^
     (1, $380)            (0, $360)               (1, $950)
        v                     v                       |
     [ATL +2] --(2, $450)--> [DFW -2] ----------------+
```

---

## 2. Formal Formulation: Minimum-Cost Flow

Let $f_{uv} \ge 0$ be the number of aircraft ferried along arc $(u, v) \in A$.

**Objective**:
$$\min \sum_{(u, v) \in A} c_{uv} \, f_{uv}$$

**Subject to**:
1. **Flow Conservation at every airport $i \in N$**:
   $$\sum_{(i, v) \in A} f_{iv} - \sum_{(u, i) \in A} f_{ui} = b_i \qquad \forall i \in N$$
   Read in plain English:
   $$\text{Outflow}(i) - \text{Inflow}(i) = \text{Supply}(i)$$
2. **Arc capacity limits**:
   $$0 \le f_{uv} \le U_{uv} \qquad \forall (u, v) \in A$$

---

## 3. Why Does Continuous LP Return Integers Here Without Binary/Int Vars?
Notice that `solve_ferry_flow` uses continuous `vtype="C"` variables, yet optimal flows turn out to be exact integers (`1, 2, 3`)!
This is a famous property called **Total Unimodularity**: when every constraint is pure flow conservation ($\text{Outflow} - \text{Inflow} = b_i$) and all supplies $b_i$ and capacities $U_{uv}$ are integers, **every corner of the LP polytope is automatically integer-valued**.

### Common Pitfall: Sign Convention Errors
Writing $\text{Inflow} - \text{Outflow} = b_i$ when $b_i > 0$ means surplus aircraft flips the direction of every supply/demand node and causes immediate `infeasible` or backwards flows. Always verify:
- Surplus ($b_i > 0$) $\implies$ more aircraft **leave** than enter $\implies \text{Out} - \text{In} = +b_i$.
- Deficit ($b_i < 0$) $\implies$ more aircraft **enter** than leave $\implies \text{Out} - \text{In} = b_i < 0$.

---

## 4. PySCIPOpt ↔ Gurobi (`gurobipy`) Mapping

| Concept | PySCIPOpt | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Arc dict vars | `f[(u, v)] = model.addVar(..., vtype="C", lb=0, ub=cap)` | `f = model.addVars(arcs, ub=caps, name="f")` |
| Outflow sum | `quicksum(f[a] for a in out_arcs[i])` | `gp.quicksum(...)` or `f.sum(i, "*")` |
| Inflow sum | `quicksum(f[a] for a in in_arcs[i])` | `gp.quicksum(...)` or `f.sum("*", i)` |
| Flow balance | `model.addCons(out - inf == supply[i], name=...)` | `model.addConstrs((f.sum(i,"*") - f.sum("*",i) == b[i] for i in N))` |

---

## 5. Exercise Instructions
Implement `solve_ferry_flow(data: FerryNetworkData) -> FerryFlowResult` in `modules/m03_network_flow/exercise.py`.

Run:
```bash
poetry run check 03
poetry run plot 03
```
