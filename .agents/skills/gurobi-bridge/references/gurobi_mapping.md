# PySCIPOpt ↔ Gurobi `gurobipy` Reference

| Modeling Task | PySCIPOpt (`pyscipopt`) | Gurobi (`gurobipy`) |
| :--- | :--- | :--- |
| Import | `from pyscipopt import Model, quicksum` | `import gurobipy as gp; from gurobipy import GRB` |
| Create Model | `model = Model("opt"); model.hideOutput()` | `m = gp.Model("opt")` |
| Continuous Var | `model.addVar("x", vtype="C", lb=0.0, ub=ub)` | `m.addVar(lb=0.0, ub=ub, vtype=GRB.CONTINUOUS, name="x")` |
| Binary Var | `model.addVar("b", vtype="B")` | `m.addVar(vtype=GRB.BINARY, name="b")` |
| Integer Var | `model.addVar("n", vtype="I", lb=lb, ub=ub)` | `m.addVar(lb=lb, ub=ub, vtype=GRB.INTEGER, name="n")` |
| Indexed Vars | `{k: model.addVar(f"x_{k}", vtype="B") for k in K}` | `x = m.addVars(K, vtype=GRB.BINARY, name="x")` |
| Sum Expression | `quicksum(expr for ...)` | `gp.quicksum(expr for ...)` or `x.sum(...)` |
| Add Constraint | `c = model.addCons(lhs <= rhs, name="name")` | `c = m.addConstr(lhs <= rhs, name="name")` |
| Objective | `model.setObjective(expr, "minimize")` | `m.setObjective(expr, GRB.MINIMIZE)` |
| Solve | `model.optimize()` | `m.optimize()` |
| Optimal Check | `model.getStatus() == "optimal"` | `m.Status == GRB.OPTIMAL` |
| Var Value | `model.getVal(v)` | `v.X` |
| Objective Value | `model.getObjVal()` | `m.ObjVal` |
| Best Bound / Gap | `model.getDualbound()`, `model.getGap()` | `m.ObjBound`, `m.MIPGap` |
| Shadow Price (LP) | `model.getDualSolVal(c)` *(presolve off)* | `c.Pi` |
| Reduced Cost (LP) | `model.getVarRedcost(v)` *(presolve off)* | `v.RC` |
| Time Limit | `model.setParam("limits/time", 10.0)` *(sec)* | `m.Params.TimeLimit = 10.0` *(sec)* |
| MIP Gap Limit | `model.setParam("limits/gap", 0.01)` | `m.Params.MIPGap = 0.01` |
| B&B Nodes Explored | `model.getNNodes()` | `m.NodeCount` |
| Search Focus | `model.setEmphasis(...)` | `m.Params.MIPFocus = 1` *(feas)* / `2` *(bound)* |
| Symmetry Breaking | Explicit ordering + SCIP presolve | `m.Params.Symmetry = 2` |
| Cutting Planes | SCIP default cuts | `m.Params.Cuts = 2` |
| Indicator Constraint | `model.addConsIndicator(...)` or Big-M | `m.addGenConstrIndicator(y, True, lhs <= rhs)` |
| Infeasibility | Custom elastic slacks (`feasRelax` pattern) | `m.computeIIS(); m.write("iis.ilp")` or `m.feasRelaxS(...)` |
