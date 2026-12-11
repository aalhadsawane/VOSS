"""Figures for the completed holder-budget and scarcity cells (WRITING_SPEC.md §8).

R01 contributes the central cell at holder budgets 2 and 4. R10 contributes the
scarcity cell at the same budgets. Both summaries are committed under
``results/``; the figures live beside them rather than in the manuscript until
the cells are written up.

    uv run python -m experiments.analysis.extra_results
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from voss.core.paths import REPO_ROOT
from voss.core.rng import stream

matplotlib.use("Agg")
import matplotlib.pyplot as plt

R01 = REPO_ROOT / "results" / "R01" / "summary.parquet"
R10_K2 = REPO_ROOT / "results" / "R10-K2" / "summary.parquet"
R10_K4 = REPO_ROOT / "results" / "R10-K4" / "summary.parquet"
OUT = REPO_ROOT / "results" / "figures"
NAMES = {
    "voss": "VOSS",
    "fixed_keepalive": "Fixed keep-alive",
    "hybrid_histogram": "Hybrid histogram",
    "on_demand": "On demand",
    "greedy_dual": "Greedy-dual",
    "eviction_aware": "Eviction-aware",
    "kpa": "KPA",
    "prereleased_keys": "Provisioned keys",
}
COLORS = {"voss": "#1f4e79"}
BOOTSTRAP = 10_000


def _mean_ci(values: pd.Series, label: str) -> tuple[float, float, float]:
    """Mean and 95% percentile bootstrap interval over seeds."""
    x = values.to_numpy(dtype=float)
    n = len(x)
    idx = stream(0, "extra.bootstrap", label, n).integers(0, n, size=(BOOTSTRAP, n))
    boot = x[idx].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return float(x.mean()), float(lo), float(hi)


def _load(path: Path) -> pd.DataFrame:
    """A committed summary with the columns these figures need."""
    if not path.exists():
        raise FileNotFoundError(f"summary is not committed: {path.relative_to(REPO_ROOT)}")
    df = pd.read_parquet(path)
    missing = {"label", "seed", "deadline_met"} - set(df.columns)
    if missing:
        raise ValueError(f"{path.name} lacks columns: {sorted(missing)}")
    if set(df.label) - set(NAMES):
        raise ValueError(f"{path.name} has unknown labels: {sorted(set(df.label) - set(NAMES))}")
    return df


def _bar(ax: plt.Axes, x: np.ndarray, df: pd.DataFrame, label: str, offset: float, width: float) -> None:
    """One bar with a 95% interval over seeds."""
    d = df[df.label.eq(label)]
    mean, lo, hi = _mean_ci(d.deadline_met, f"extra.{label}")
    ax.bar(
        x + offset,
        mean * 100.0,
        width,
        yerr=[[(mean - lo) * 100.0], [(hi - mean) * 100.0]],
        color=COLORS.get(label, "#9aa7b4"),
        capsize=1.5,
        error_kw={"linewidth": 0.7},
    )


def _save(fig: plt.Figure, path: Path) -> None:
    """Write a deterministic PDF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    path.write_bytes(buf.getvalue())


def holders_figure() -> bytes:
    """R01 central cell: deadlines met at holder budgets 2 and 4."""
    df = _load(R01)
    df = df[df["voss.keys.max_holders"].isin([2, 4])]
    labels = [label for label in NAMES if label in set(df.label)]
    labels.sort(key=lambda label: -df[(df.label.eq(label)) & (df["voss.keys.max_holders"].eq(2))].deadline_met.mean())
    budgets = [2, 4]
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, ax = plt.subplots(figsize=(3.5, 2.8))
        x = np.arange(len(labels))
        width = 0.36
        for i, budget in enumerate(budgets):
            for j, label in enumerate(labels):
                _bar(ax, x[j : j + 1], df[df["voss.keys.max_holders"].eq(budget)], label, (i - 0.5) * width, width)
        ax.set_xticks(x, [NAMES[label] for label in labels], rotation=35, ha="right")
        ax.set_ylabel("Deadlines met (%)")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
        ax.legend([f"K={budget}" for budget in budgets], fontsize=6, frameon=False, ncol=2, loc="upper center")
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    return buf.getvalue()


def scarcity_figure() -> bytes:
    """R10 scarcity cell: deadlines met at holder budgets 2 and 4, when available."""
    frames = [("K=2", _load(R10_K2))]
    if R10_K4.exists():
        frames.append(("K=4", _load(R10_K4)))
    labels = sorted(
        set(frames[0][1].label),
        key=lambda label: -frames[0][1][frames[0][1].label.eq(label)].deadline_met.mean(),
    )
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, ax = plt.subplots(figsize=(3.5, 2.8))
        x = np.arange(len(labels))
        width = 0.36
        for i, (_name, df) in enumerate(frames):
            for j, label in enumerate(labels):
                _bar(ax, x[j : j + 1], df, label, (i - (len(frames) - 1) / 2) * width, width)
        ax.set_xticks(x, [NAMES[label] for label in labels], rotation=35, ha="right")
        ax.set_ylabel("Deadlines met (%)")
        ax.set_ylim(0, max(20.0, ax.get_ylim()[1]))
        ax.grid(axis="y", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
        ax.legend([name for name, _ in frames], fontsize=6, frameon=False, ncol=2, loc="upper center")
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    return buf.getvalue()


def write() -> None:
    """Write both figures under ``results/figures``."""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "holders.pdf").write_bytes(holders_figure())
    (OUT / "scarcity.pdf").write_bytes(scarcity_figure())


if __name__ == "__main__":
    write()
    print(f"wrote {OUT.relative_to(REPO_ROOT)}/holders.pdf and scarcity.pdf")
