"""Raw-log figures of the central R01/R02 cell (docs/architecture/06-experiments.md; WRITING_SPEC.md §8).

Reads the compact extracted data in ``results/raw_figures`` and writes ``manuscript/figures/latency.pdf``
(response-time and slowdown CDFs, synchronous invocations, seeds 1-10 pooled) and ``manuscript/figures/episode.pdf``
(one function, seed 1, window 14400-21600 s, VOSS against hybrid histogram). The extraction itself is in
``experiments.analysis.raw_figure_extract``; the data note is ``docs/validation/raw-figure-stats.md``.

    uv run python -m experiments.analysis.raw_figures
"""

from __future__ import annotations

import io
import json
from typing import Any

import matplotlib
import numpy as np
import pandas as pd
from voss.core.paths import REPO_ROOT

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = REPO_ROOT / "results" / "raw_figures"
OUT_LATENCY = REPO_ROOT / "manuscript" / "figures" / "latency.pdf"
OUT_EPISODE = REPO_ROOT / "manuscript" / "figures" / "episode.pdf"
NAMES = {
    "voss": "VOSS",
    "hybrid_histogram": "Hybrid histogram",
    "on_demand": "On demand",
    "fixed_keepalive": "Fixed keep-alive",
    "prereleased_keys": "Keys on K workers",
    "eviction_aware": "Eviction-aware",
    "kpa": "Autoscaler",
    "greedy_dual": "Greedy-dual",
}
ORDER = [
    "voss",
    "hybrid_histogram",
    "on_demand",
    "fixed_keepalive",
    "prereleased_keys",
    "eviction_aware",
    "kpa",
    "greedy_dual",
]
STYLE = {
    "voss": ("#1f4e79", "-", 1.5),
    "hybrid_histogram": ("#d55e00", "-", 1.2),
    "on_demand": ("#0072b2", "--", 0.9),
    "fixed_keepalive": ("#009e73", "--", 0.9),
    "prereleased_keys": ("#cc79a7", "-.", 0.9),
    "eviction_aware": ("#e69f00", "-.", 0.9),
    "kpa": ("#56b4e9", ":", 1.0),
    "greedy_dual": ("#7f7f7f", ":", 1.0),
}


def _save_pdf(fig: Any) -> bytes:
    """Deterministic PDF bytes of ``fig`` (no timestamps), then close the figure."""
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return buf.getvalue()


def _clean(ax: Any, grid_axis: str = "both") -> None:
    """Remove top and right spines, put a light grid below the data."""
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.grid(axis=grid_axis, color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)


def _cdf_points(hist: pd.DataFrame, label: str, metric: str) -> tuple[np.ndarray, np.ndarray]:
    """Step-CDF points ``(x, percent)`` from one system's histogram bins, starting at zero."""
    g = hist[(hist.label == label) & (hist.metric == metric)].sort_values("bin_left", kind="stable")
    counts = g["count"].to_numpy(dtype=float)
    cum = np.cumsum(counts)
    total = float(cum[-1]) if len(cum) else 0.0
    y = np.r_[0.0, 100.0 * cum / max(total, 1.0)]
    x = np.r_[float(g["bin_left"].iloc[0]), g["bin_right"].to_numpy(dtype=float)]
    return x, y


def _latency_panel(
    ax: Any,
    hist: pd.DataFrame,
    metric: str,
    xlim: tuple[float, float],
    ticks: tuple[float, ...],
    title: str,
    xlabel: str,
    ylabel: str,
) -> None:
    """One CDF panel, one line per provisioning system."""
    for label in ORDER:
        x, y = _cdf_points(hist, label, metric)
        color, ls, lw = STYLE[label]
        ax.step(x, y, where="post", color=color, linestyle=ls, linewidth=lw, label=NAMES[label])
    ax.set_xscale("log")
    ax.set_xlim(*xlim)
    ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_title(title, fontsize=8)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _clean(ax)


def latency_figure() -> bytes:
    """Two panels: response-time CDF and slowdown CDF of synchronous invocations, seeds 1-10 pooled."""
    hist = pd.read_parquet(DATA / "latency_hist.parquet")
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.65))
        _latency_panel(
            axes[0],
            hist,
            "response_time",
            (0.01, 40.0),
            (0.01, 0.1, 1.0, 10.0),
            "(a) Response time",
            "Response time (s)",
            "Synchronous invocations (%)",
        )
        _latency_panel(
            axes[1],
            hist,
            "slowdown",
            (1.0, 30000.0),
            (1.0, 10.0, 100.0, 1000.0, 10000.0),
            "(b) Slowdown",
            "Slowdown (response time / warm run time)",
            "",
        )
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=4,
            frameon=False,
            fontsize=6.2,
            bbox_to_anchor=(0.5, 1.01),
            handlelength=2.2,
            columnspacing=1.2,
        )
        fig.tight_layout(rect=(0, 0, 1, 0.85))
        return _save_pdf(fig)


def _holder_step(ax: Any, holders: pd.DataFrame, label: str, t0: float, t1: float) -> None:
    """Step curve of holders of the episode function, with triangles at session-end departures."""
    h = holders[holders.label == label].sort_values("t", kind="stable")
    x = np.r_[(h["t"].to_numpy(dtype=float) - t0) / 60.0, (t1 - t0) / 60.0]
    y = np.r_[h["holders"].to_numpy(dtype=float), float(h["holders"].iloc[-1])]
    color, ls, lw = STYLE[label]
    ax.step(x, y, where="post", color=color, linestyle=ls, linewidth=lw, label=NAMES[label])
    dep = h[(h.kind == "key_dropped") & (h.reason == "session_end")]
    ax.plot(
        (dep["t"].to_numpy(dtype=float) - t0) / 60.0,
        dep["holders"].to_numpy(dtype=float),
        marker="v",
        markersize=4,
        linestyle="none",
        color=color,
    )


def _episode_series_panel(
    ax: Any, bins: pd.DataFrame, column: str, ylabel: str, t0: float, t1: float, xlabel: str = ""
) -> None:
    """Step curve per system of a per-minute binned series of the episode function."""
    for label in ("voss", "hybrid_histogram"):
        b = bins[bins.label == label].sort_values("t_start", kind="stable")
        x = ((b["t_start"].to_numpy(dtype=float) + b["t_end"].to_numpy(dtype=float)) / 2.0 - t0) / 60.0
        color, ls, lw = STYLE[label]
        ax.step(x, b[column].to_numpy(dtype=float), where="mid", color=color, linestyle=ls, linewidth=lw)
    ax.set_xlim(0.0, (t1 - t0) / 60.0)
    ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    _clean(ax, "y")


def episode_figure() -> bytes:
    """Three stacked panels for one function while key holders leave: holders, waiting, missed deadlines."""
    bins = pd.read_parquet(DATA / "episode_bins.parquet")
    holders = pd.read_parquet(DATA / "episode_holders.parquet")
    meta = json.loads((DATA / "metadata.json").read_text())["episode_figure"]
    t0, t1 = float(meta["window_s"][0]), float(meta["window_s"][1])
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, axes = plt.subplots(3, 1, figsize=(3.5, 4.35), sharex=True)
        dep = holders[(holders.kind == "key_dropped") & (holders.reason == "session_end")]
        for ax in axes:
            for t in sorted(set(dep["t"].to_numpy(dtype=float))):
                ax.axvline((t - t0) / 60.0, color="#999999", linewidth=0.5, linestyle=":", zorder=0)
        for label in ("voss", "hybrid_histogram"):
            _holder_step(axes[0], holders, label, t0, t1)
        axes[0].set_ylabel("Key holders")
        axes[0].set_ylim(0, float(holders["holders"].max()) + 1.5)
        axes[0].set_yticks(range(0, int(holders["holders"].max()) + 2, 2))
        _clean(axes[0], "y")
        _episode_series_panel(axes[1], bins, "waiting_mean", "Waiting invocations", t0, t1)
        _episode_series_panel(axes[2], bins, "missed", "Missed deadlines\nper minute", t0, t1, "Minutes after warm-up")
        axes[2].set_xticks([0, 20, 40, 60, 80, 100, 120])
        handles, labels = axes[0].get_legend_handles_labels()
        fig.suptitle(f"Function {meta['function']}, seed {meta['seed']}", fontsize=8, y=0.995)
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=2,
            frameon=False,
            fontsize=7,
            bbox_to_anchor=(0.5, 0.965),
            handlelength=2.2,
        )
        fig.tight_layout(rect=(0, 0, 1, 0.91))
        return _save_pdf(fig)


def write() -> None:
    """Write the two raw-log figures as deterministic PDFs."""
    OUT_LATENCY.parent.mkdir(parents=True, exist_ok=True)
    OUT_LATENCY.write_bytes(latency_figure())
    OUT_EPISODE.write_bytes(episode_figure())


if __name__ == "__main__":
    write()
    print(f"wrote {OUT_LATENCY.relative_to(REPO_ROOT)} and {OUT_EPISODE.relative_to(REPO_ROOT)}")
