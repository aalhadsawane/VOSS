"""Extract the compact raw-log figure data in ``results/raw_figures`` from raw run directories.

The raw logs are the 80 runs of the central R01/R02 cell (500 workers, rate_mult 4.4, K=8, seeds 1-10, eight
provisioning systems; docs/architecture/06-experiments.md). The filters match ``experiments.analysis.metrics`` and
the committed compact data is the input of ``experiments.analysis.raw_figures``.

    uv run python -m experiments.analysis.raw_figure_extract --manifest central_runs.csv --out results/raw_figures
    uv run python -m experiments.analysis.raw_figure_extract --episode-meta results/raw_figures/metadata.json \\
        --out results/raw_figures

``central_runs.csv`` has columns ``path,label,seed,run,result_hash``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from voss.core.paths import REPO_ROOT

WARMUP = 14400.0
WINDOW = 10.0
LAT_LOG10 = (-4.0, 3.0, 300)
SLOW_LOG10 = (-2.0, 8.0, 300)
INV_COLS = ["fn", "slo_class", "t_arrive", "e2e", "deadline", "outcome"]


def hist_edges(spec: tuple[float, float, int]) -> np.ndarray:
    """Log-spaced histogram edges from ``(log10_lo, log10_hi, bins_per_decade)``."""
    lo, hi, per_decade = spec
    n = round((hi - lo) * per_decade)
    return np.geomspace(10.0**lo, 10.0**hi, n + 1)


def episodes_from(d: pd.DataFrame) -> dict[str, float]:
    """Episode counts and shares with the logic of ``metrics.episodes`` (10 s, miss share > 0.5)."""
    g = (
        d.assign(win=(d.t_arrive // WINDOW).astype(int))
        .groupby(["fn", "win"], sort=True)
        .agg(n=("miss", "size"), missed=("miss", "sum"))
        .reset_index()
    )
    bad = g[g.missed / g.n > 0.5].sort_values(["fn", "win"], kind="stable")
    n_ep, ep_s = 0, 0.0
    for _, b in bad.groupby("fn", sort=True):
        runs = (b.win.diff() != 1).cumsum()
        for _, r in b.groupby(runs):
            n_ep += 1
            ep_s += (int(r.win.max()) + 1 - int(r.win.min())) * WINDOW
    missed_total, missed_in = int(d.miss.sum()), int(bad.missed.sum())
    return {
        "episodes": n_ep,
        "episode_s": float(ep_s),
        "missed_total": missed_total,
        "missed_in_episodes": missed_in,
        "invocations_in_episodes": int(bad.n.sum()),
    }


def _read_warm(path: Path) -> dict[str, float]:
    """Per-function warm run time (s) at its mapped input size."""
    return {str(k): float(v) for k, v in json.loads(path.read_text()).items()}


def _run_rows(r: Any, d: pd.DataFrame, lat: np.ndarray, slow: np.ndarray, ok: np.ndarray) -> dict[str, Any]:
    """Per-run latency validation row."""
    return {
        "run": str(r.run),
        "label": str(r.label),
        "seed": int(r.seed),
        "result_hash": str(r.result_hash),
        "sync_invocations": len(d),
        "censored": float((~ok).mean()),
        "p50_lat": float(np.quantile(lat, 0.50)),
        "p99_lat": float(np.quantile(lat, 0.99)),
        "p50_slow": float(np.quantile(slow, 0.50)),
        "p99_slow": float(np.quantile(slow, 0.99)),
        "min_lat": float(lat.min()),
        "max_lat": float(lat.max()),
        "min_slow": float(slow.min()),
        "max_slow": float(slow.max()),
    }


def _hist_rows(
    metric: str, counts: dict[str, np.ndarray], edges: np.ndarray, labels: list[str]
) -> list[dict[str, Any]]:
    """Long table of histogram bins for one metric."""
    rows: list[dict[str, Any]] = []
    for label in sorted(labels):
        for i, c in enumerate(counts[label]):
            rows.append(
                {
                    "metric": metric,
                    "label": label,
                    "bin_left": float(edges[i]),
                    "bin_right": float(edges[i + 1]),
                    "count": int(c),
                }
            )
    return rows


def _latency_row(
    r: Any, warm: dict[str, float], lat_edges: np.ndarray, slow_edges: np.ndarray
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Latency, slowdown and index-row statistics of one raw run."""
    path = Path(str(r.path))
    df = pd.read_parquet(path / "invocations.parquet", columns=INV_COLS)
    d = df[(df.slo_class == 0) & (df.t_arrive >= WARMUP)].copy()
    ok = d.outcome.eq("ok").to_numpy()
    lat = np.where(ok, d.e2e.to_numpy(dtype=float), d.deadline.to_numpy(dtype=float))
    base = d.fn.map(warm).to_numpy(dtype=float)
    if np.isnan(base).any():
        raise ValueError(f"missing warm run time for a function in {r.run}")
    slow = lat / np.maximum(base, 1e-9)
    hist_row = {
        "label": str(r.label),
        "lat": np.histogram(lat, bins=lat_edges)[0],
        "slow": np.histogram(slow, bins=slow_edges)[0],
    }
    stats = _run_rows(r, d, lat, slow, ok)
    d["miss"] = ~(ok & (d.e2e.to_numpy(dtype=float) <= d.deadline.to_numpy(dtype=float)))
    ep = episodes_from(d)
    ep_row = {
        "run": str(r.run),
        "label": str(r.label),
        "seed": int(r.seed),
        "sync_invocations": len(d),
        **ep,
        "miss_share": float(d.miss.mean()),
        "episode_miss_share": float(ep["missed_in_episodes"] / ep["missed_total"])
        if ep["missed_total"]
        else float("nan"),
    }
    return hist_row, stats, ep_row


def extract_cell(manifest: Path, out: Path, warm_map: Path) -> None:
    """Extract latency histograms, per-run latency stats and per-run episode statistics."""
    warm = _read_warm(warm_map)
    lat_edges, slow_edges = hist_edges(LAT_LOG10), hist_edges(SLOW_LOG10)
    runs = pd.read_csv(manifest)
    labels = sorted(runs["label"].unique())
    lat_counts = {k: np.zeros(len(lat_edges) - 1, dtype=np.int64) for k in labels}
    slow_counts = {k: np.zeros(len(slow_edges) - 1, dtype=np.int64) for k in labels}
    lat_rows, ep_rows = [], []
    for r in runs.itertuples(index=False):
        hist_row, stats, ep_row = _latency_row(r, warm, lat_edges, slow_edges)
        label = str(hist_row["label"])
        lat_counts[label] += hist_row["lat"]
        slow_counts[label] += hist_row["slow"]
        lat_rows.append(stats)
        ep_rows.append(ep_row)
    out.mkdir(parents=True, exist_ok=True)
    hist = pd.DataFrame(
        _hist_rows("response_time", lat_counts, lat_edges, labels)
        + _hist_rows("slowdown", slow_counts, slow_edges, labels)
    )
    hist.to_parquet(out / "latency_hist.parquet", index=False)
    pd.DataFrame(lat_rows).to_parquet(out / "latency_runs.parquet", index=False)
    pd.DataFrame(ep_rows).to_parquet(out / "episode_runs.parquet", index=False)


def _apply_key_event(active: set[int], kind: str, worker: int) -> None:
    """Open a holding on ``key_release`` or close it on ``key_dropped`` (metrics._intervals semantics)."""
    if kind == "key_release":
        active.add(worker)
    elif worker in active:
        active.remove(worker)


def _holder_series(path: Path, tenant: str, t0: float, t1: float) -> pd.DataFrame:
    """Holder count at ``t0`` and step changes in ``[t0, t1)`` from key release and drop events."""
    ev = pd.read_parquet(path / "events.parquet", columns=["t", "kind", "worker", "tenant", "reason"])
    kg = ev[(ev.tenant == tenant) & ev.kind.isin(["key_release", "key_dropped"]) & (ev.t < t1)]
    kg = kg.sort_values("t", kind="stable")
    active: set[int] = set()
    for r in kg.itertuples(index=False):
        if float(r.t) > t0:
            break
        _apply_key_event(active, str(r.kind), int(r.worker))
    rows: list[dict[str, Any]] = [{"t": t0, "holders": len(active), "kind": "start", "reason": "", "worker": -1}]
    for r in kg.itertuples(index=False):
        t = float(r.t)
        if t <= t0:
            continue
        _apply_key_event(active, str(r.kind), int(r.worker))
        reason = "" if pd.isna(r.reason) else str(r.reason)
        rows.append({"t": t, "holders": len(active), "kind": str(r.kind), "reason": reason, "worker": int(r.worker)})
    return pd.DataFrame(rows)


def _episode_bins(path: Path, label: str, fn: str, t0: float, t1: float, bin_s: float) -> pd.DataFrame:
    """Per-minute waiting and missed-deadline series for one run of the episode function."""
    inv = pd.read_parquet(
        path / "invocations.parquet",
        columns=["inv", "fn", "slo_class", "t_arrive", "t_done", "e2e", "deadline", "outcome"],
    )
    d = inv[(inv.fn == fn) & (inv.slo_class == 0)]
    a, b = d.t_arrive.to_numpy(dtype=float), d.t_done.to_numpy(dtype=float)
    miss = ~(d.outcome.eq("ok").to_numpy() & (d.e2e.to_numpy(dtype=float) <= d.deadline.to_numpy(dtype=float)))
    edges = np.arange(t0, t1 + bin_s, bin_s)
    inw = (a >= t0) & (a < t1)
    arrivals, _ = np.histogram(a[inw], bins=edges)
    missed, _ = np.histogram(a[inw & miss], bins=edges)
    rows = []
    for i in range(len(edges) - 1):
        lo, hi = float(edges[i]), float(edges[i + 1])
        overlap = np.maximum(0.0, np.minimum(b, hi) - np.maximum(a, lo))
        rows.append(
            {
                "label": label,
                "t_start": lo,
                "t_end": hi,
                "waiting_mean": float(overlap.sum() / (hi - lo)),
                "arrivals": int(arrivals[i]),
                "missed": int(missed[i]),
            }
        )
    return pd.DataFrame(rows)


def extract_episode(meta_path: Path, out: Path) -> None:
    """Extract the holder and per-minute series of the episode figure from its two raw run directories."""
    meta = json.loads(meta_path.read_text())["episode_figure"]
    t0, t1, bin_s = (float(meta["window_s"][0]), float(meta["window_s"][1]), float(meta["bin_s"]))
    holder_parts, bin_parts = [], []
    for label in ("voss", "hybrid_histogram"):
        paths = meta.get("run_paths") or meta["runs"]
        path = Path(str(paths[label]))
        h = _holder_series(path, str(meta["tenant_key"]), t0, t1).assign(label=label)
        h = h[["label", "t", "holders", "kind", "reason", "worker"]]
        b = _episode_bins(path, label, str(meta["function"]), t0, t1, bin_s)
        holder_parts.append(h)
        bin_parts.append(b)
    out.mkdir(parents=True, exist_ok=True)
    pd.concat(holder_parts, ignore_index=True).to_parquet(out / "episode_holders.parquet", index=False)
    pd.concat(bin_parts, ignore_index=True).to_parquet(out / "episode_bins.parquet", index=False)


def main() -> None:
    """CLI: extract the cell tables or the episode series."""
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", type=Path)
    p.add_argument("--warm-map", type=Path, default=REPO_ROOT / "results/raw_figures/warm_run_s.json")
    p.add_argument("--episode-meta", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.manifest:
        extract_cell(a.manifest, a.out, a.warm_map)
    if a.episode_meta:
        extract_episode(a.episode_meta, a.out)


if __name__ == "__main__":
    main()
