# Module 04 — MILP, Binary Decisions & Big-M Linearization

## 1. Intuition: From Fractional Flows to Yes/No Decisions
You cannot assign $0.4$ of an Airbus A320 and $0.6$ of a Boeing 737 to a flight, nor can you open $0.25$ of a maintenance hangar. When variables must take integer or binary $\{0, 1\}$ values, we move from LP (**GLOP**) to **Mixed-Integer Linear Programming (MILP)** using **SCIP**.

---

## 2. Formal Formulation: Fleet Assignment & Hangar Opening

Let:
- $x_{f, k} \in \{0, 1\}$: $1$ if flight $f \in F$ is assigned to fleet type $k \in K$.
- $y_h \in \{0, 1\}$: $1$ if contractor hangar at airport $h \in H$ is opened overnight.

**Objective** (minimize flight operating costs + fixed hangar opening costs):
$$\min \sum_{f \in F, \, k \in K} c_{f, k} \, x_{f, k} + \sum_{h \in H} F_h \, y_h$$

**Subject to**:
1. **Exact flight coverage** (every flight gets exactly one fleet):
   $$\sum_{k \in K} x_{f, k} = 1 \qquad \forall f \in F$$
2. **Fleet availability**:
   $$\sum_{f \in F} x_{f, k} \le N_k \qquad \forall k \in K$$
3. **Noise curfews & route restrictions** (forbidden $(f, k)$ pairs):
   $$x_{f, k} = 0 \qquad \forall (f, k) \in \text{Forbidden}$$
4. **Big-M Hangar Linking Constraint** (if any flight assigned to a hangar-requiring fleet $k^*$ lands at $h$, hangar $h$ must be open):
   $$\sum_{f : \text{dest}(f) = h} x_{f, k^*} \le M_h \, y_h \qquad \forall h \in H$$

---

## 3. Why Big-M Works — And Why Tight $M$ Matters
In constraint (4), we want the logical implication:
$$\text{"If } \sum x_{f, k^*} \ge 1 \text{ then } y_h = 1\text{"}$$

We **cannot** write Python `if sum(x) > 0: cost += F_h` inside a linear solver. Instead, Big-M encodes the implication linearly:
- If $y_h = 0$, the RHS is $0$, forcing every $x_{f, k^*} = 0$.
- If $y_h = 1$, the RHS becomes $M_h$, allowing up to $M_h$ flights to land at $h$.

### Pitfall: Picking $M_h = 10^9$!
A huge $M_h$ causes a weak LP relaxation: the solver can set $y_h = \frac{1}{10^9} \approx 0$ in the root LP relaxation and pay almost zero hangar cost, causing branch-and-bound to explore far more nodes.
**Rule of thumb**: Always choose the **tightest valid upper bound** for $M_h$:
$$M_h = |\{ f \in F : \text{dest}(f) = h \}|$$

---

## 4. OR-Tools (`pywraplp`) ↔ Gurobi (`gurobipy`) Mapping

| Concept | OR-Tools `pywraplp` (SCIP) | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Create MILP solver | `solver = pywraplp.Solver.CreateSolver("SCIP")` | `model = gp.Model("fleet_hangar")` |
| Binary variable | `x = solver.BoolVar("x")` | `x = model.addVar(vtype=GRB.BINARY, name="x")` |
| Integer variable | `n = solver.IntVar(0, 10, "n")` | `n = model.addVar(vtype=GRB.INTEGER, lb=0, ub=10)` |
| Fix variable to 0 | `solver.Add(x == 0)` (or `ub=0`) | `x.UB = 0` or `model.addConstr(x == 0)` |
| Round binary output | `x.solution_value() > 0.5` | `x.X > 0.5` |

---

## 5. Exercise Instructions
Implement `solve_fleet_and_hangar(data: FleetHangarData) -> FleetHangarResult` in `modules/m04_milp_linearization/exercise.py`.

Run:
```bash
poetry run check 04
poetry run plot 04
```
