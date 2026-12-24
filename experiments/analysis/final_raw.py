"""Load and validate the raw-log compact central-cell figures data (docs/validation/raw-figure-stats.md).

Inputs are the 80 central-cell runs (8 provisioning systems x seeds 1-10) extracted from raw logs into
``results/raw_figures``: per-run episode counts/durations/misses and per-run latency percentiles.
The episode table and macros pool episodes by summing counts over the ten seeds, matching the data note.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from voss.core.paths import REPO_ROOT

from experiments.analysis.final_data import SEEDS, SYSTEM_ORDER

RAW_DIR = REPO_ROOT / "results" / "raw_figures"
EPISODE_RUNS = RAW_DIR / "episode_runs.parquet"
LATENCY_RUNS = RAW_DIR / "latency_runs.parquet"
EPISODE_REQUIRED = (
    "label",
    "seed",
    "sync_invocations",
    "episodes",
    "episode_s",
    "missed_total",
    "missed_in_episodes",
)
LATENCY_REQUIRED = ("label", "seed", "sync_invocations", "censored", "p50_lat", "p50_slow")


@dataclass(frozen=True)
class EpisodeStats:
    """One system's episode statistics over the ten central-cell seeds."""

    label: str
    episodes_per_seed: float
    duration_per_seed: float
    mean_length_s: float
    missed_inside_pct: float


@dataclass(frozen=True)
class LatencyStats:
    """One system's pooled latency-figure statistics over the ten central-cell seeds."""

    label: str
    censored_pct: float
    median_s: float
    median_slowdown: float


def _load_runs(path: Path, required: tuple[str, ...], name: str) -> pd.DataFrame:
    """Validate one raw-figure per-run table: 8 systems x seeds 1-10, one row per (label, seed)."""
    if not path.exists():
        raise FileNotFoundError(f"{name} raw-figure data is missing: {path}")
    df = pd.read_parquet(path)
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"{name} lacks columns: {sorted(missing)}")
    if len(df) != len(SYSTEM_ORDER) * SEEDS or set(df.label) != set(SYSTEM_ORDER):
        raise ValueError(f"{name} must have {len(SYSTEM_ORDER) * SEEDS} rows for the eight systems")
    if sorted(int(s) for s in df.seed.unique()) != list(range(1, SEEDS + 1)):
        raise ValueError(f"{name} seeds are {sorted(int(s) for s in df.seed.unique())}")
    counts = df.groupby("label").seed.nunique()
    if bool((counts != SEEDS).any()):
        raise ValueError(f"{name} is not complete: {counts.to_dict()}")
    if df.groupby(["label", "seed"]).size().max() != 1:
        raise ValueError(f"{name} has duplicate (label, seed) rows")
    return df


def load_episode_runs() -> pd.DataFrame:
    """The 80 per-run episode records for the central cell (each matches the R02 summary)."""
    return _load_runs(EPISODE_RUNS, EPISODE_REQUIRED, "episode_runs")


def load_latency_runs() -> pd.DataFrame:
    """The 80 per-run latency/slowdown records for the central cell (seeds 1-10)."""
    return _load_runs(LATENCY_RUNS, LATENCY_REQUIRED, "latency_runs")


def episode_stats(df: pd.DataFrame | None = None) -> dict[str, EpisodeStats]:
    """Per-system episode aggregates: means over seeds; length and missed share are pooled ratios."""
    if df is None:
        df = load_episode_runs()
    out: dict[str, EpisodeStats] = {}
    for label, d in df.groupby("label", sort=True):
        me = float(d.episodes.mean())
        md = float(d.episode_s.mean())
        length = float(d.episode_s.sum() / d.episodes.sum())
        missed = 100.0 * float(d.missed_in_episodes.sum() / d.missed_total.sum())
        out[str(label)] = EpisodeStats(str(label), me, md, length, missed)
    return out


def latency_stats(df: pd.DataFrame | None = None) -> dict[str, LatencyStats]:
    """Per-system latency aggregates: mean over seeds of censored share, median response and slowdown."""
    if df is None:
        df = load_latency_runs()
    out: dict[str, LatencyStats] = {}
    for label, d in df.groupby("label", sort=True):
        out[str(label)] = LatencyStats(
            str(label),
            100.0 * float(d.censored.mean()),
            float(d.p50_lat.mean()),
            float(d.p50_slow.mean()),
        )
    return out
