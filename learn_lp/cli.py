"""CLI entrypoints for `poetry run check` and `poetry run plot`."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from learn_lp.loader import MODULES, normalize_module_id


def check_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run diagnostic LP/MILP exercise checks.")
    parser.add_argument("module", nargs="?", default="all", help="Module number (01..09, m01, or 'all').")
    parser.add_argument("--solutions", action="store_true", help="Verify reference solutions instead of student stubs.")
    args = parser.parse_args(argv)

    env = os.environ.copy()
    if args.solutions:
        env["LEARN_LP_USE_SOLUTIONS"] = "1"

    if args.module.lower() == "all":
        targets = ["modules"]
        label = "all modules (01-09)"
    else:
        mid = normalize_module_id(args.module)
        spec = MODULES[mid]
        targets = [f"modules/{spec.package}/test_exercise.py"]
        label = f"Module {mid}: {spec.title}"

    mode = "reference solutions" if args.solutions else "student exercises"
    print(f"[learn-lp] Checking {label} ({mode})...")
    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=short", *targets]
    result = subprocess.run(cmd, env=env, check=False)
    return result.returncode


def plot_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Matplotlib schedule/LP visualizations in outputs/.")
    parser.add_argument("module", nargs="?", default="all", help="Module number (01..09, m01, or 'all').")
    parser.add_argument("--solutions", action="store_true", help="Plot reference solutions instead of student stubs.")
    parser.add_argument("--out-dir", default="outputs", help="Output directory for PNG charts.")
    args = parser.parse_args(argv)

    if args.solutions:
        os.environ["LEARN_LP_USE_SOLUTIONS"] = "1"

    from learn_lp import viz

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    mids = list(MODULES.keys()) if args.module.lower() == "all" else [normalize_module_id(args.module)]
    for mid in mids:
        out_path = viz.render_module(mid, out_dir)
        print(f"[learn-lp] Saved Module {mid} plot -> {out_path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in {"check", "plot"}:
        sub, rest = sys.argv[1], sys.argv[2:]
        raise SystemExit(check_main(rest) if sub == "check" else plot_main(rest))
    raise SystemExit(check_main())
