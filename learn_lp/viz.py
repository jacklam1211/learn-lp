"""Headless Matplotlib (Agg) schedule and LP/MILP PNG visualizers."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from learn_lp.loader import load_data_module, load_solver


def _fmt_hhmm(minutes: int) -> str:
    day = minutes // 1440
    rem = minutes % 1440
    hh, mm = divmod(rem, 60)
    return f"D{day + 1} {hh:02d}:{mm:02d}" if day > 0 else f"{hh:02d}:{mm:02d}"


def _plot_m01(out_dir: Path) -> Path:
    data = load_data_module("01").DEFAULT_DATA
    res = load_solver("01")(data)

    x_jet = np.linspace(0, data.jet_capacity_liters * 1.05, 300)
    y_saf = np.linspace(0, data.saf_capacity_liters * 1.1, 300)
    X, Y = np.meshgrid(x_jet, y_saf)
    feasible = (
        (X + Y >= data.min_total_liters)
        & ((1 - data.min_saf_ratio) * Y - data.min_saf_ratio * X >= 0)
        & (data.jet_co2_kg_per_liter * X + data.saf_co2_kg_per_liter * Y <= data.max_co2_kg)
        & (X <= data.jet_capacity_liters)
        & (Y <= data.saf_capacity_liters)
    )

    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.contourf(X / 1000, Y / 1000, feasible.astype(float), levels=[0.5, 1.5], colors=["#cfe8fc"], alpha=0.8)
    ax.plot(x_jet / 1000, (data.min_total_liters - x_jet) / 1000, label="Total Uplift >= 100k L")
    ax.plot(x_jet / 1000, (data.min_saf_ratio / (1 - data.min_saf_ratio)) * x_jet / 1000, label="SAF Mandate >= 20%")
    ax.plot(
        x_jet / 1000,
        (data.max_co2_kg - data.jet_co2_kg_per_liter * x_jet) / data.saf_co2_kg_per_liter / 1000,
        label="CO2 Cap <= 215t",
    )
    ax.scatter([res.jet_liters / 1000], [res.saf_liters / 1000], color="#d62728", s=90, zorder=5, label=f"Optimum (${res.total_cost:,.0f})")
    ax.set_xlim(0, data.jet_capacity_liters / 1000 * 1.05)
    ax.set_ylim(0, data.saf_capacity_liters / 1000 * 1.1)
    ax.set_xlabel("Jet-A1 (thousands of liters)")
    ax.set_ylabel("SAF (thousands of liters)")
    ax.set_title("M01 — Aviation Fuel Blend Feasible Region & Optimal Corner")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.3)
    out = out_dir / "m01_fuel_blend.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m02(out_dir: Path) -> Path:
    data = load_data_module("02").DEFAULT_DATA
    res = load_solver("02")(data)

    banks = list(data.banks)
    alloc = [res.allocated[b] for b in banks]
    short = [res.shortfall[b] for b in banks]
    duals = [res.slot_shadow_prices[b] for b in banks]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    ax1.bar(banks, alloc, label="Allocated", color="#2b7bba")
    ax1.bar(banks, short, bottom=alloc, label="Shortfall", color="#e67e22")
    ax1.set_title(f"Slot Allocation vs Shortfall (Cost: ${res.total_cost:,.0f})")
    ax1.set_ylabel("Flights")
    ax1.legend()
    ax1.grid(axis="y", alpha=0.3)

    ax2.bar(banks, duals, color="#8e44ad")
    ax2.axhline(0, color="black", linewidth=0.8)
    ax2.set_title("Slot Capacity Shadow Prices (DualValue)")
    ax2.set_ylabel("$/extra slot")
    ax2.grid(axis="y", alpha=0.3)

    out = out_dir / "m02_slot_sensitivity.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m03(out_dir: Path) -> Path:
    data = load_data_module("03").DEFAULT_DATA
    res = load_solver("03")(data)

    pos = {"JFK": (0.85, 0.78), "ORD": (0.55, 0.72), "ATL": (0.72, 0.25), "DFW": (0.42, 0.25), "LAX": (0.12, 0.50)}
    fig, ax = plt.subplots(figsize=(8.5, 5))
    for arc in data.arcs:
        x1, y1 = pos[arc.origin]
        x2, y2 = pos[arc.dest]
        flow = res.flows[(arc.origin, arc.dest)]
        active = flow > 1e-4
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#1f77b4" if active else "#cccccc",
                lw=1.5 + flow * 1.4 if active else 1.0,
                shrinkA=18,
                shrinkB=18,
            ),
        )
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if active:
            ax.text(mx, my + 0.03, f"f={flow:.0f} (${arc.cost_per_aircraft:.0f})", fontsize=8, ha="center", color="#0b3c5d", fontweight="bold")

    for ap, (x, y) in pos.items():
        sup = data.net_supply[ap]
        color = "#2ecc71" if sup > 0 else ("#e74c3c" if sup < 0 else "#95a5a6")
        ax.scatter([x], [y], s=750, color=color, edgecolors="black", zorder=5)
        ax.text(x, y, f"{ap}\n({sup:+.0f})", ha="center", va="center", fontsize=8, fontweight="bold", zorder=6)

    ax.set_xlim(0, 1)
    ax.set_ylim(0.05, 0.95)
    ax.axis("off")
    ax.set_title(f"M03 — Min-Cost Aircraft Ferry Flow (Total Cost: ${res.total_cost:,.0f})")
    out = out_dir / "m03_ferry_flow.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m04(out_dir: Path) -> Path:
    data = load_data_module("04").DEFAULT_DATA
    res = load_solver("04")(data)

    fids = [f.flight_id for f in data.flights]
    fleets = list(data.fleets)
    mat = np.zeros((len(fleets), len(fids)))
    for j, fid in enumerate(fids):
        k = res.assigned_fleet[fid]
        mat[fleets.index(k), j] = 1.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.imshow(mat, cmap="Blues", aspect="auto")
    ax1.set_xticks(range(len(fids)))
    ax1.set_xticklabels([f"{f.flight_id}\n(->{f.dest})" for f in data.flights], fontsize=8)
    ax1.set_yticks(range(len(fleets)))
    ax1.set_yticklabels(fleets)
    ax1.set_title(f"Fleet Assignment (Open Hangars: {', '.join(res.open_hangars)})")
    for i in range(len(fleets)):
        for j in range(len(fids)):
            if mat[i, j] > 0.5:
                ax1.text(j, i, "ASSIGNED", ha="center", va="center", color="white", fontsize=7, fontweight="bold")

    ax2.bar(["Operating", "Hangar Fixed", "Total"], [res.operating_cost, res.hangar_cost, res.total_cost], color=["#3498db", "#e67e22", "#2c3e50"])
    ax2.set_title("M04 — Cost Breakdown ($)")
    ax2.grid(axis="y", alpha=0.3)

    out = out_dir / "m04_fleet_hangar.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _draw_gantt(ax, tail_ids, items, title: str):
    """items: list of (tail_id, start_min, end_min, label, color, hatch)."""
    t_idx = {tid: i for i, tid in enumerate(tail_ids)}
    for tid, s, e, label, color, hatch in items:
        y = t_idx[tid]
        rect = patches.Rectangle((s / 60.0, y - 0.32), (e - s) / 60.0, 0.64, facecolor=color, edgecolor="black", hatch=hatch, alpha=0.88)
        ax.add_patch(rect)
        ax.text((s + e) / 120.0, y, label, ha="center", va="center", fontsize=7, color="white" if not hatch else "black", fontweight="bold")
    ax.set_yticks(range(len(tail_ids)))
    ax.set_yticklabels(tail_ids)
    ax.set_ylim(-0.6, len(tail_ids) - 0.4)
    ax.set_xlabel("Time (hours from D1 00:00)")
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)


def _plot_m05(out_dir: Path) -> Path:
    data = load_data_module("05").DEFAULT_DATA
    res = load_solver("05")(data)
    fmap = {f.flight_id: f for f in data.flights}
    items = [
        (tid, fmap[fid].dep_min, fmap[fid].arr_min, f"{fid}\n{fmap[fid].origin}-{fmap[fid].dest}", "#2b7bba", "")
        for tid, route in res.tail_routes.items()
        for fid in route
    ]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    _draw_gantt(ax, [t.tail_id for t in data.tails], items, f"M05 — Aircraft Tail Gantt (Total Cost: ${res.total_cost:,.0f})")
    ax.set_xlim(6, 21)
    out = out_dir / "m05_tail_gantt.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m06(out_dir: Path) -> Path:
    data = load_data_module("06").DEFAULT_DATA
    res = load_solver("06")(data)
    fmap = {f.flight_id: f for f in data.flights}
    tids = [t.tail_id for t in data.tails]

    base_items = [
        (f.base_tail, f.base_dep_min, f.base_arr_min, f"{f.flight_id} {f.origin}-{f.dest}", "#7f8c8d", "")
        for f in data.flights
    ]
    opt_items = []
    for fid, leg in res.assigned_legs.items():
        f = fmap[fid]
        changed = (leg.tail_id != f.base_tail) or (leg.shift_min != 0)
        color = "#e67e22" if changed else "#2b7bba"
        lbl = f"{fid} ({leg.shift_min:+d}m)" if leg.shift_min != 0 else fid
        opt_items.append((leg.tail_id, leg.dep_min, leg.arr_min, lbl, color, ""))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6), sharex=True)
    _draw_gantt(ax1, tids, base_items, f"Baseline Schedule (${res.baseline_cost:,.0f})")
    _draw_gantt(ax2, tids, opt_items, f"Optimized Schedule (${res.total_cost:,.0f}; orange = retimed/swapped)")
    ax2.set_xlim(5.5, 22)
    out = out_dir / "m06_retiming_comparison.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m07(out_dir: Path) -> Path:
    data = load_data_module("07").DEFAULT_DATA
    res = load_solver("07")(data)
    fmap = {f.flight_id: f for f in data.flights}
    tids = [t.tail_id for t in data.tails]

    items = [
        (tid, fmap[fid].dep_min, fmap[fid].arr_min, f"{fid} ({fmap[fid].block_hours:.1f}h)", "#2b7bba", "")
        for tid, route in res.tail_routes.items()
        for fid in route
    ]
    for chk in res.checks:
        items.append((chk.tail_id, chk.start_min, chk.end_min, f"MAINT@{chk.base}", "#f1c40f", "//"))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.5))
    _draw_gantt(ax1, tids, items, f"M07 — Flight & Maintenance Gantt (Total Cost: ${res.total_cost:,.0f})")
    ax1.set_xlim(6, 46)

    for tail in data.tails:
        tid = tail.tail_id
        xs = [0.0]
        ys = [tail.init_hours]
        chks = {(c.after_flight, c.before_flight): c for c in res.checks if c.tail_id == tid}
        route = res.tail_routes[tid]
        cur_h = tail.init_hours
        for idx, fid in enumerate(route):
            f = fmap[fid]
            xs.extend([f.dep_min / 60.0, f.arr_min / 60.0])
            cur_h += f.block_hours
            ys.extend([ys[-1], cur_h])
            if idx + 1 < len(route) and (fid, route[idx + 1]) in chks:
                c = chks[(fid, route[idx + 1])]
                xs.extend([c.start_min / 60.0, c.end_min / 60.0])
                ys.extend([cur_h, 0.0])
                cur_h = 0.0
        ax2.plot(xs, ys, marker="o", linewidth=2, label=tid)

    ax2.axhline(data.max_hours_between_checks, color="#e74c3c", linestyle="--", label=f"H_max = {data.max_hours_between_checks}h")
    ax2.set_xlim(6, 46)
    ax2.set_ylim(0, data.max_hours_between_checks + 1.5)
    ax2.set_xlabel("Time (hours from D1 00:00)")
    ax2.set_ylabel("Cumulative Flight Hours")
    ax2.set_title("Cumulative Flight Hours Sawtooth (with Maintenance Resets)")
    ax2.legend()
    ax2.grid(alpha=0.3)

    out = out_dir / "m07_maintenance_routing.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m08(out_dir: Path) -> Path:
    data = load_data_module("08").DEFAULT_DATA
    res = load_solver("08", "solve_integrated_schedule")(data)
    fmap = {f.flight_id: f for f in data.flights}
    tids = [t.tail_id for t in data.tails]

    base_items = [
        (f.base_tail, f.base_dep_min, f.base_arr_min, f"{f.flight_id}", "#7f8c8d", "")
        for f in data.flights
    ]
    opt_items = []
    for fid, leg in res.assigned_legs.items():
        f = fmap[fid]
        changed = (leg.tail_id != f.base_tail) or (leg.shift_min != 0)
        opt_items.append((leg.tail_id, leg.dep_min, leg.arr_min, fid, "#e67e22" if changed else "#2b7bba", ""))
    for chk in res.checks:
        opt_items.append((chk.tail_id, chk.start_min, chk.end_min, f"CHK@{chk.base}", "#f1c40f", "//"))

    fig = plt.figure(figsize=(12, 7))
    gs = fig.add_gridspec(2, 2, width_ratios=[3, 1])
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[1, 0], sharex=ax1)
    ax3 = fig.add_subplot(gs[:, 1])

    _draw_gantt(ax1, tids, base_items, f"Baseline Schedule (${res.baseline_cost:,.0f})")
    _draw_gantt(ax2, tids, opt_items, f"Optimized Schedule (${res.total_cost:,.0f}, Gap={res.mip_gap:.2%})")
    ax2.set_xlim(6, 42)

    ax3.bar(["Baseline", "Optimized"], [res.baseline_cost, res.total_cost], color=["#7f8c8d", "#27ae60"])
    ax3.set_title("Total Schedule Cost ($)")
    ax3.grid(axis="y", alpha=0.3)
    savings = res.baseline_cost - res.total_cost
    ax3.text(1, res.total_cost + 300, f"-${savings:,.0f}", ha="center", fontweight="bold", color="#27ae60")

    out = out_dir / "m08_capstone_schedule.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


def _plot_m09(out_dir: Path) -> Path:
    mod_data = load_data_module("09")
    rel_res = load_solver("09", "compare_relaxation_tightness")(mod_data.DEFAULT_BASE_DATA)
    crew_res = load_solver("09", "solve_crew_shift_allocation")(mod_data.DEFAULT_CREW_DATA, True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

    labels = ["Weak LP\nRelaxation", "Tight LP\nRelaxation", "MILP\nOptimum"]
    vals = [rel_res.weak_lp_bound, rel_res.tight_lp_bound, rel_res.milp_optimal_cost]
    colors = ["#e74c3c", "#2ecc71", "#2b7bba"]
    bars = ax1.bar(labels, vals, color=colors)
    ax1.set_ylabel("Objective Cost ($)")
    ax1.set_title("Root LP Relaxation Bound vs MILP Optimum")
    ax1.set_ylim(0, max(vals) * 1.18)
    ax1.grid(axis="y", alpha=0.3)
    ax1.text(0, vals[0] + 250, f"${vals[0]:,.0f}\n({rel_res.weak_gap_pct:.1f}% gap)", ha="center", fontsize=8, fontweight="bold")
    ax1.text(1, vals[1] + 250, f"${vals[1]:,.0f}\n({rel_res.tight_gap_pct:.1f}% gap)", ha="center", fontsize=8, fontweight="bold")
    ax1.text(2, vals[2] + 250, f"${vals[2]:,.0f}\n(nodes={rel_res.tight_bb_nodes})", ha="center", fontsize=8, fontweight="bold")

    teams = [f"Team {k}" for k in range(mod_data.DEFAULT_CREW_DATA.num_teams)]
    reg_hrs = [max(0, h - ot) for h, ot in zip(crew_res.team_hours, crew_res.team_overtime)]
    ot_hrs = list(crew_res.team_overtime)
    y_pos = np.arange(len(teams))
    ax2.barh(y_pos, reg_hrs, label="Regular Hours", color="#3498db")
    ax2.barh(y_pos, ot_hrs, left=reg_hrs, label="Overtime (IntVar)", color="#e67e22")
    ax2.axvline(mod_data.DEFAULT_CREW_DATA.regular_hours_cap, color="#e74c3c", linestyle="--", label="Regular Cap")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(teams)
    ax2.invert_yaxis()
    ax2.set_xlabel("Assigned Maintenance Hours")
    ax2.set_title(f"Canonical Crew Shift Allocation (Cost: ${crew_res.total_cost:,.0f})")
    ax2.legend(loc="lower right", fontsize=8)
    ax2.grid(axis="x", alpha=0.3)

    out = out_dir / "m09_mip_relaxation_tuning.png"
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out


_PLOTTERS = {
    "01": _plot_m01,
    "02": _plot_m02,
    "03": _plot_m03,
    "04": _plot_m04,
    "05": _plot_m05,
    "06": _plot_m06,
    "07": _plot_m07,
    "08": _plot_m08,
    "09": _plot_m09,
}


def render_module(module_id: str, out_dir: Path) -> Path:
    if module_id not in _PLOTTERS:
        raise ValueError(f"No plotter registered for module {module_id}.")
    return _PLOTTERS[module_id](out_dir)
