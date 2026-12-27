"""Result figures from the committed summaries (WRITING_SPEC.md §3, §8; docs/REVISION_PLAN.md V12).

``main.pdf`` shows deadlines met against holder budget K for all eight R01 systems, one panel per
load level, with 95% intervals over seeds. ``region.pdf`` shows the valid R03 systems over pool size,
load and notice share; invalid ``trusted_hosts`` rows are excluded and noted in the figure.
"""

from __future__ import annotations

import io
from typing import Any, cast

import matplotlib
import numpy as np
import pandas as pd
from voss.core.paths import REPO_ROOT

from experiments.analysis.final_data import (
    BUDGETS,
    LOADS,
    NOTICES,
    SYSTEM_NAMES,
    SYSTEM_ORDER,
    WORKERS,
    load_r01,
    load_r03,
    mean_ci,
)
from experiments.analysis.final_r07 import r07_stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

SYSTEM_STYLE = {
    "voss": ("#1f4e79", "o", "-", 1.5, 3.0),
    "on_demand": ("#8d99ae", "s", "--", 0.8, 2.4),
    "fixed_keepalive": ("#4e79a7", "^", "-", 0.8, 2.5),
    "hybrid_histogram": ("#59a14f", "o", "-", 0.8, 2.4),
    "kpa": ("#e15759", "v", "-", 0.8, 2.4),
    "greedy_dual": ("#f28e2b", "D", "-", 0.8, 2.3),
    "eviction_aware": ("#b07aa1", "P", "-", 0.8, 2.4),
    "prereleased_keys": ("#9c755f", "X", "-", 0.8, 2.4),
}
BUDGET_VALUES = tuple(-1 if budget is None else budget for budget in BUDGETS)
BUDGET_TICKS = ["2", "4", "8", "16", "$\\infty$"]


def _save_pdf(fig: Figure) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return buf.getvalue()


def _r01_figure_data(r01: pd.DataFrame) -> dict[tuple[str, float, int], tuple[float, float, float]]:
    data: dict[tuple[str, float, int], tuple[float, float, float]] = {}
    for label in SYSTEM_ORDER:
        for load in LOADS:
            for budget in BUDGET_VALUES:
                d = r01[r01.label.eq(label) & r01["scenario.load.rate_mult"].eq(load) & r01.budget.eq(budget)]
                ci = mean_ci(d.deadline_met, f"R01.figure.{label}.{load}.{budget}")
                data[(label, load, budget)] = (ci[0] * 100.0, ci[1] * 100.0, ci[2] * 100.0)
    return data


def _plot_main_panel(ax: Axes, data: dict[tuple[str, float, int], tuple[float, float, float]], load: float) -> None:
    x = np.arange(len(BUDGET_VALUES))
    for label in SYSTEM_ORDER:
        color, marker, style, width, size = SYSTEM_STYLE[label]
        cells = [data[(label, load, budget)] for budget in BUDGET_VALUES]
        mean = np.array([c[0] for c in cells])
        err = np.array([[c[0] - c[1] for c in cells], [c[2] - c[0] for c in cells]])
        ax.errorbar(
            x,
            mean,
            yerr=err,
            color=color,
            marker=marker,
            linestyle=style,
            linewidth=width,
            markersize=size,
            capsize=1.2,
            elinewidth=0.5,
            label=SYSTEM_NAMES[label],
            zorder=4 if label == "voss" else 2,
        )
    ax.set_title(f"Load {load:g}")
    ax.set_xticks(x, BUDGET_TICKS)
    ax.set_xlabel("Holder budget $K$")
    ax.set_xlim(-0.25, len(BUDGET_VALUES) - 0.75)
    ax.set_ylim(20, 100)
    ax.set_yticks(np.arange(20, 101, 10))
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def main_figure() -> bytes:
    """Deadlines met against K for all eight R01 systems, one panel per load, 95% intervals."""
    r01 = load_r01()
    data = _r01_figure_data(r01)
    rc = {"font.size": 8, "font.family": "serif", "axes.titlesize": 8, "legend.fontsize": 6.2}
    with plt.rc_context(cast(Any, rc)):
        fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.0), sharey=True)
        for ax, load in zip(axes, LOADS, strict=True):
            _plot_main_panel(ax, data, load)
        axes[0].set_ylabel("Deadlines met (%)")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="lower center",
            ncol=4,
            frameon=False,
            bbox_to_anchor=(0.5, 0.01),
            columnspacing=1.0,
            handlelength=1.8,
        )
        fig.tight_layout(rect=(0, 0.17, 1, 1))
        return _save_pdf(fig)


def _region_means(df: pd.DataFrame) -> pd.Series:
    keys = [
        "label",
        "scenario.workers",
        "scenario.load.rate_mult",
        "scenario.churn.graceful_frac",
    ]
    return df.groupby(keys).deadline_met.mean() * 100.0


def _plot_region_panel(ax: Axes, means: pd.Series, load: float, notice: float) -> None:
    x = np.arange(len(WORKERS))
    for label in SYSTEM_ORDER:
        color, marker, style, width, size = SYSTEM_STYLE[label]
        values = [float(means.loc[(label, workers, load, notice)]) for workers in WORKERS]
        ax.plot(
            x,
            values,
            color=color,
            marker=marker,
            linestyle=style,
            linewidth=width,
            markersize=size,
            label=SYSTEM_NAMES[label],
            zorder=4 if label == "voss" else 2,
        )
    ax.set_title(f"Load {load:g}, notice {notice * 100:g}%")
    ax.set_xticks(x, [str(worker) for worker in WORKERS])
    ax.set_xlim(-0.25, len(WORKERS) - 0.75)
    ax.set_ylim(40, 95)
    ax.set_yticks(np.arange(40, 91, 10))
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def region_figure() -> bytes:
    """R03 deadlines met over pool size, load and notice share for the eight valid systems."""
    df = load_r03()
    means = _region_means(df)
    rc = {"font.size": 8, "font.family": "serif", "axes.titlesize": 7.5, "legend.fontsize": 6.2}
    with plt.rc_context(cast(Any, rc)):
        fig, axes = plt.subplots(3, 2, figsize=(7.2, 5.6), sharex=True, sharey=True)
        for row, load in enumerate(LOADS):
            for col, notice in enumerate(NOTICES):
                _plot_region_panel(axes[row, col], means, load, notice)
                if row == 2:
                    axes[row, col].set_xlabel("Workers in the pool")
                if col == 0:
                    axes[row, col].set_ylabel("Deadlines met (%)")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="lower center",
            ncol=4,
            frameon=False,
            bbox_to_anchor=(0.5, 0.055),
            columnspacing=1.0,
            handlelength=1.8,
        )
        fig.text(
            0.5,
            0.012,
            "Excludes trusted hosts: committed rows are invalid (0% deadlines met, 100% censored).",
            ha="center",
            fontsize=6,
            style="italic",
        )
        fig.tight_layout(rect=(0, 0.155, 1, 0.99))
        return _save_pdf(fig)


def holders_figure() -> bytes:
    """Four small panels for the central R01 key holders, distinct holders, releases and warm memory."""
    df = load_r01()
    central = df[(df["scenario.load.rate_mult"] == 4.4) & (df.budget == 8)]
    means = central.groupby("label")[["holders_mean", "distinct_per_version", "releases_per_h", "warm_mb"]].mean()
    order = sorted(SYSTEM_ORDER, key=lambda label: (label != "voss", SYSTEM_NAMES[label]))
    panels = [
        ("Mean key holders", "holders_mean", 1.0),
        ("Distinct holders per version", "distinct_per_version", 1.0),
        ("Key releases per hour", "releases_per_h", 1.0),
        ("Warm memory (GiB)", "warm_mb", 1.0 / 1024.0),
    ]
    rc = {"font.size": 7.5, "font.family": "serif", "axes.titlesize": 7.5, "xtick.labelsize": 6.5}
    with plt.rc_context(cast(Any, rc)):
        fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.55), sharey=True)
        y = np.arange(len(order))
        for ax, (title, col, scale) in zip(axes, panels, strict=True):
            vals = [float(means.loc[label, col]) * scale for label in order]
            colors = ["#1f4e79" if label == "voss" else "#9aa7b4" for label in order]
            ax.barh(y, vals, color=colors, height=0.72)
            ax.set_title(title)
            ax.set_yticks(y)
            if ax is axes[0]:
                ax.set_yticklabels([SYSTEM_NAMES[label] for label in order])
                ax.set_ylim(len(order) - 0.5, -0.5)
            ax.grid(axis="x", color="#dddddd", linewidth=0.6)
            ax.set_axisbelow(True)
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            top = max(vals) if vals else 1.0
            for yi, value in zip(y, vals, strict=True):
                label = f"{value:.0f}" if abs(value) >= 10 else f"{value:.1f}"
                ax.text(value + top * 0.02, float(yi), label, va="center", fontsize=5.8)
            ax.set_xlim(0, top * 1.28)
        fig.tight_layout(w_pad=0.35)
        return _save_pdf(fig)


def load_figure() -> bytes:
    """VOSS pool and per-function utilisation against K at the three loads."""
    df = load_r01()
    voss = df[df.label.eq("voss")]
    means = voss.groupby(["scenario.load.rate_mult", "budget"])[["utilisation", "fn_util_p50"]].mean() * 100.0
    colors = {2.2: "#4e79a7", 4.4: "#f28e2b", 6.3: "#e15759"}
    markers = {2.2: "o", 4.4: "s", 6.3: "^"}
    rc = {"font.size": 8, "font.family": "serif", "axes.titlesize": 8, "legend.fontsize": 6.8}
    with plt.rc_context(cast(Any, rc)):
        fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.55), sharex=True)
        x = np.arange(len(BUDGET_VALUES))
        for ax, (col, title) in zip(
            axes,
            (("utilisation", "Pool utilisation (%)"), ("fn_util_p50", "Median function utilisation (%)")),
            strict=True,
        ):
            for load in LOADS:
                vals = [float(means.loc[(load, budget), col]) for budget in BUDGET_VALUES]
                ax.plot(
                    x,
                    vals,
                    color=colors[load],
                    marker=markers[load],
                    linewidth=1.3,
                    markersize=3.5,
                    label=f"Load {load:g}",
                )
            ax.set_title(title)
            ax.set_xticks(x, BUDGET_TICKS)
            ax.set_xlabel("Holder budget $K$")
            ax.set_ylim(0, 100)
            ax.grid(axis="y", color="#dddddd", linewidth=0.6)
            ax.set_axisbelow(True)
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
        axes[0].set_ylabel("Utilisation (%)")
        axes[1].legend(loc="upper right", frameon=False)
        fig.tight_layout()
        return _save_pdf(fig)


def _style_axes(ax: Axes, title: str, *, log_y: bool = False) -> None:
    """Apply the shared three-panel style for the forge figure."""
    ax.set_title(title)
    ax.set_xlabel("Audit probability $p$ (%)")
    ax.set_xticks([0, 1, 5], ["0", "1", "5"])
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    if log_y:
        ax.set_yscale("log")


def forge_figure() -> bytes:
    """R05 forged counts and deadlines met against audit probability for four owner settings."""
    df = pd.read_parquet(REPO_ROOT / "results" / "R05" / "summary.parquet")
    keys = ["scenario.physical_frac", "scenario.adversary.params.forge_p", "voss.audit.p"]
    means = df.groupby(keys)[["wrong_answers", "forged_results", "deadline_met"]].mean().reset_index()
    combos = sorted(
        means[["scenario.physical_frac", "scenario.adversary.params.forge_p"]].drop_duplicates().itertuples(index=False)
    )
    colors = ["#4e79a7", "#f28e2b", "#59a14f", "#b07aa1"]
    markers = ["o", "s", "^", "D"]
    rc = {"font.size": 7.8, "font.family": "serif", "axes.titlesize": 7.8, "legend.fontsize": 6.2}
    with plt.rc_context(cast(Any, rc)):
        fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.55))
        for idx, (phys, forge) in enumerate(combos):
            d = means[
                means["scenario.physical_frac"].eq(phys) & means["scenario.adversary.params.forge_p"].eq(forge)
            ].sort_values("voss.audit.p")
            label = f"{phys * 100:g}% class P, {forge * 100:g}% forged"
            xs = d["voss.audit.p"].to_numpy() * 100.0
            for ax, col in zip(axes, ("wrong_answers", "forged_results", "deadline_met"), strict=True):
                ys = d[col].to_numpy(dtype=float)
                if col == "deadline_met":
                    ys = ys * 100.0
                ax.plot(
                    xs,
                    ys,
                    color=colors[idx],
                    marker=markers[idx],
                    linewidth=1.2,
                    markersize=3.5,
                    label=label,
                )
        titles = ("Forged answers per run (log)", "Forged results per run (log)", "Deadlines met (%)")
        for idx, (ax, title) in enumerate(zip(axes, titles, strict=True)):
            _style_axes(ax, title, log_y=idx < 2)
        axes[2].set_ylim(40, 90)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
        fig.tight_layout(rect=(0, 0.12, 1, 1))
        return _save_pdf(fig)


def _sensitivity_summary(ax: Axes, variants: list[Any]) -> None:
    """Add the extreme-change summary box to the sensitivity figure."""
    neg, pos = variants[:4], variants[-3:]
    lines = ["Largest negative changes:"] + [f"  {s.description} ({s.diff_pp:+.1f} pp)" for s in neg]
    lines += ["Largest positive change:"] + [f"  {s.description} ({s.diff_pp:+.1f} pp)" for s in pos]
    ax.text(
        0.015,
        0.97,
        "\n".join(lines),
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=6.0,
        bbox={"facecolor": "white", "edgecolor": "#cccccc", "boxstyle": "round,pad=0.3", "alpha": 0.95},
    )


def sensitivity_figure() -> bytes:
    """All 94 R07 changes sorted by their difference from VOSS, with 95% intervals."""
    stats = r07_stats()
    variants = sorted((s for label, s in stats.items() if label != "voss"), key=lambda s: s.diff_pp)
    x = np.array([s.diff_pp for s in variants])
    lo = np.array([s.diff_lo for s in variants])
    hi = np.array([s.diff_hi for s in variants])
    y = np.arange(len(variants))
    colors = np.where(hi < 0, "#d62728", np.where(lo > 0, "#2ca02c", "#8d99ae"))
    rc = {"font.size": 7.8, "font.family": "serif", "axes.titlesize": 8, "legend.fontsize": 6.2}
    with plt.rc_context(cast(Any, rc)):
        fig, ax = plt.subplots(1, 1, figsize=(6.8, 3.35))
        ax.errorbar(
            x,
            y,
            xerr=[x - lo, hi - x],
            fmt="o",
            color="#5b6b7a",
            ecolor="#c5ced6",
            elinewidth=0.7,
            markersize=2.8,
            capsize=1.0,
            zorder=2,
        )
        ax.scatter(x, y, c=colors, s=12, zorder=3)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Difference from VOSS (deadlines met, percentage points; right is better)")
        ax.set_yticks([])
        ax.set_ylabel("All 94 one-at-a-time changes, sorted")
        ax.grid(axis="x", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        _sensitivity_summary(ax, variants)
        ax.set_xlim(min(lo) - 4, max(hi) + 7)
        fig.tight_layout()
        return _save_pdf(fig)
