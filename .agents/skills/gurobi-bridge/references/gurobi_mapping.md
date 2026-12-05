# OR-Tools `pywraplp` ↔ Gurobi `gurobipy` Reference

| Modeling Task | OR-Tools `pywraplp` | Gurobi `gurobipy` |
| :--- | :--- | :--- |
| Import | `from ortools.linear_solver import pywraplp` | `import gurobipy as gp; from gurobipy import GRB` |
| LP Solver | `solver = pywraplp.Solver.CreateSolver("GLOP")` | `m = gp.Model("lp")` |
| MILP Solver | `solver = pywraplp.Solver.CreateSolver("SCIP")` | `m = gp.Model("milp")` |
| Continuous Var | `solver.NumVar(0.0, ub, "x")` | `m.addVar(lb=0.0, ub=ub, vtype=GRB.CONTINUOUS, name="x")` |
| Binary Var | `solver.BoolVar("b")` | `m.addVar(vtype=GRB.BINARY, name="b")` |
| Integer Var | `solver.IntVar(lb, ub, "n")` | `m.addVar(lb=lb, ub=ub, vtype=GRB.INTEGER, name="n")` |
| Indexed Vars | `{k: solver.BoolVar(f"x_{k}") for k in K}` | `x = m.addVars(K, vtype=GRB.BINARY, name="x")` |
| Sum Expression | `solver.Sum(expr for ...)` | `gp.quicksum(expr for ...)` or `x.sum(...)` |
| Add Constraint | `c = solver.Add(lhs <= rhs, "name")` | `c = m.addConstr(lhs <= rhs, name="name")` |
| Add Many Constrs | `for i in I: solver.Add(...)` | `m.addConstrs((... for i in I), name="c")` |
| Objective | `solver.Minimize(expr)` | `m.setObjective(expr, GRB.MINIMIZE)` |
| Solve | `status = solver.Solve()` | `m.optimize()` |
| Optimal Check | `status == pywraplp.Solver.OPTIMAL` | `m.Status == GRB.OPTIMAL` |
| Var Value | `v.solution_value()` | `v.X` |
| Objective Value | `solver.Objective().Value()` | `m.ObjVal` |
| Best Bound / Gap | `solver.Objective().BestBound()` | `m.ObjBound`, `m.MIPGap` |
| Shadow Price (LP) | `c.DualValue()` | `c.Pi` |
| Reduced Cost (LP) | `v.ReducedCost()` | `v.RC` |
| Time Limit | `solver.SetTimeLimit(10_000)` *(ms)* | `m.Params.TimeLimit = 10.0` *(seconds)* |
| MIP Gap Limit | `solver.SetSolverSpecificParametersAsString("limits/gap = 0.01")` | `m.Params.MIPGap = 0.01` |
| Infeasibility | Custom elastic slacks (`feasRelax` pattern) | `m.computeIIS(); m.write("iis.ilp")` or `m.feasRelaxS(...)` |
| B&B Nodes Explored | `solver.nodes()` | `m.NodeCount` |
| Search Focus | SCIP emphasis parameters | `m.Params.MIPFocus = 1` *(feas)* / `2` *(bound)* |
| Symmetry Breaking | Explicit ordering + SCIP presolve | `m.Params.Symmetry = 2` |
| Cutting Planes | SCIP default cuts | `m.Params.Cuts = 2` |
| Indicator Constraint | Big-M `x <= M * y` | `m.addGenConstrIndicator(y, True, lhs <= rhs)` |
