# Module 01 — Linear Programming Foundations & Geometry

## 1. Intuition: What Is a Linear Program?
In airline operations, you constantly allocate scarce resources—aircraft, fuel, runway slots, hangar bays—to minimize cost or maximize profit while respecting hard operational limits.

A **Linear Program (LP)** has three ingredients:
1. **Decision Variables** ($x \ge 0$): continuous quantities the solver chooses (e.g., liters of Jet-A1 vs. Sustainable Aviation Fuel).
2. **Linear Objective Function**: a single number to minimize or maximize, formed by weighted sums ($c_1 x_1 + c_2 x_2$). No $x^2$, $\max()$, or `if` statements.
3. **Linear Constraints**: inequalities or equalities ($a_1 x_1 + a_2 x_2 \le b$) carving out a convex polygon (or polytope in higher dimensions) called the **feasible region**.

### Why Do Optimal Solutions Live at Corners?
Because both the objective and all constraints are flat (linear), pushing a flat cost line across a convex polygon always hits an extreme **vertex (corner point)** last before leaving the feasible region. That is why the **Simplex** algorithm walks along polygon edges from corner to corner, and why **SCIP** (via **PySCIPOpt**) solves LPs at the root node in milliseconds.

```text
SAF (x_saf)
  ^
  |    \   CO2 cap line
  |     \   * <-- optimal corner where constraints intersect
  |      \ /|
  |       X | <-- feasible region (shaded polygon)
  |      / \|
  +-----------------> Jet-A1 (x_jet)
```

---

## 2. Formal Formulation: Aviation Fuel Blending

Let:
- $x_{\text{jet}} \ge 0$: liters of conventional Jet-A1 fuel purchased.
- $x_{\text{saf}} \ge 0$: liters of Sustainable Aviation Fuel (SAF) purchased.

**Objective** (minimize total fuel procurement cost):
$$\min \; c_{\text{jet}} \, x_{\text{jet}} + c_{\text{saf}} \, x_{\text{saf}}$$

**Subject to**:
1. **Total fuel uplift requirement**:
   $$x_{\text{jet}} + x_{\text{saf}} \ge D_{\min}$$
2. **Minimum SAF blend mandate** ($\ge \rho_{\min}$ of total uplift):
   $$x_{\text{saf}} \ge \rho_{\min} (x_{\text{jet}} + x_{\text{saf}}) \iff (1 - \rho_{\min}) x_{\text{saf}} - \rho_{\min} x_{\text{jet}} \ge 0$$
3. **Emissions cap** (regulatory $\text{CO}_2$ budget):
   $$e_{\text{jet}} \, x_{\text{jet}} + e_{\text{saf}} \, x_{\text{saf}} \le E_{\max}$$
4. **Tank / supply upper bounds**:
   $$0 \le x_{\text{jet}} \le U_{\text{jet}}, \qquad 0 \le x_{\text{saf}} \le U_{\text{saf}}$$

---

## 3. Why Write the SAF Ratio Like That? (Pitfall Check)
- **Wrong (Nonlinear!)**: $\frac{x_{\text{saf}}}{x_{\text{jet}} + x_{\text{saf}}} \ge \rho_{\min}$. Division by a decision variable makes the model nonlinear and rejected by LP solvers.
- **Right (Cross-Multiplied Linear)**: Since $x_{\text{jet}} + x_{\text{saf}} \ge D_{\min} > 0$, multiplying both sides by $(x_{\text{jet}} + x_{\text{saf}})$ preserves the inequality sign and produces a clean linear constraint:
  $$-\rho_{\min} x_{\text{jet}} + (1 - \rho_{\min}) x_{\text{saf}} \ge 0$$

---

## 4. PySCIPOpt ↔ Gurobi (`gurobipy`) Mapping

Notice how closely **PySCIPOpt** mirrors **Gurobi (`gurobipy`)**—making your onboarding seamless:

| Concept | PySCIPOpt | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Create model | `model = Model("fuel_blend"); model.hideOutput()` | `model = gp.Model("fuel_blend")` |
| Continuous var | `x = model.addVar("jet", vtype="C", lb=0.0, ub=cap)` | `x = model.addVar(lb=0.0, ub=cap, name="jet")` |
| Add constraint | `model.addCons(x + y >= demand, name="demand")` | `model.addConstr(x + y >= demand, name="demand")` |
| Minimize objective | `model.setObjective(c1 * x + c2 * y, "minimize")` | `model.setObjective(c1 * x + c2 * y, GRB.MINIMIZE)` |
| Solve | `model.optimize()` | `model.optimize()` |
| Check optimal | `model.getStatus() == "optimal"` | `model.Status == GRB.OPTIMAL` |
| Read value | `model.getVal(x)` | `x.X` |
| Objective value | `model.getObjVal()` | `model.ObjVal` |

---

## 5. Exercise Instructions
Open `modules/m01_lp_foundations/exercise.py` and implement `solve_fuel_blend(data: FuelBlendData) -> FuelBlendResult` using `pyscipopt.Model`.

Run checks and plot the 2D feasible region:
```bash
poetry run check 01
poetry run plot 01
```
