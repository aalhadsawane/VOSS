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
