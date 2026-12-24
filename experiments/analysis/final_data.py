"""Loaders and validators for the completed held-out summaries (docs/REVISION_PLAN.md V12;
WRITING_SPEC.md §8).

R01, R03 and R04 are validated for complete grids before any number is computed. The R03 rows labelled
``trusted_hosts`` and the R09 summary are excluded: their committed rows are all missed deadlines and
censored (0% deadlines met, 100% censored) and are treated as invalid (reported in RESULTS_MACROS.md).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from voss.core.paths import REPO_ROOT
from voss.core.rng import stream

R01_SUMMARY = REPO_ROOT / "results" / "R01" / "summary.parquet"
R03_SUMMARY = REPO_ROOT / "results" / "R03" / "summary.parquet"
R04_SUMMARY = REPO_ROOT / "results" / "R04" / "summary.parquet"
BOOTSTRAP = 10_000
SEEDS = 10

SYSTEM_ORDER = (
    "voss",
    "on_demand",
    "fixed_keepalive",
    "hybrid_histogram",
    "kpa",
    "greedy_dual",
    "eviction_aware",
    "prereleased_keys",
)
SYSTEM_NAMES = {
    "voss": "VOSS",
    "on_demand": "On demand",
    "fixed_keepalive": "Fixed keep-alive",
    "hybrid_histogram": "Hybrid histogram",
    "kpa": "Autoscaler",
    "greedy_dual": "Greedy-dual",
    "eviction_aware": "Eviction-aware",
    "prereleased_keys": "Keys on K workers",
}
SYSTEM_LATEX = {
    "voss": "\\voss{}",
    "on_demand": "On demand",
    "fixed_keepalive": "Fixed keep-alive",
    "hybrid_histogram": "Hybrid histogram",
    "kpa": "Autoscaler",
    "greedy_dual": "Greedy-dual",
    "eviction_aware": "Eviction-aware",
    "prereleased_keys": "Keys on $K$ workers",
}
DROP_NAMES = {
    "voss": "VOSS",
    "fixed_timeout": "Fixed timeout",
    "hedged": "Second request",
    "consecutive_ejection": "Consecutive ejection",
}
DROP_WORDS = {
    "voss": "Voss",
    "fixed_timeout": "FixedTimeout",
    "hedged": "Hedged",
    "consecutive_ejection": "Consecutive",
}
LOADS = (2.2, 4.4, 6.3)
BUDGETS = (2, 4, 8, 16, -1)  # internal budget -1 is the unbounded budget (NaN in the summary)
WORKERS = (100, 300, 500)
NOTICES = (0.0, 0.5)
ALPHAS = (0.0, 0.1, 0.2)
LOAD_WORDS = {2.2: "Low", 4.4: "Mid", 6.3: "High"}
BUDGET_WORDS = {2: "Two", 4: "Four", 8: "Eight", 16: "Sixteen", -1: "Unbounded"}
WORKER_WORDS = {100: "Hundred", 300: "ThreeHundred", 500: "FiveHundred"}
NOTICE_WORDS = {0.0: "NoNotice", 0.5: "Notice"}
ALPHA_WORDS = {0.0: "Zero", 0.1: "Ten", 0.2: "Twenty"}

R01_REQUIRED = (
    "label",
    "seed",
    "scenario.load.rate_mult",
    "voss.keys.max_holders",
    "deadline_met",
    "holders_mean",
    "holders_peak",
    "distinct_per_version",
    "releases_per_h",
    "warm_mb",
    "utilisation",
    "fn_util_p50",
    "fn_util_p95",
    "censored",
)
R03_REQUIRED = (
    "label",
    "seed",
    "scenario.workers",
    "scenario.load.rate_mult",
    "scenario.churn.graceful_frac",
    "deadline_met",
    "censored",
)
R04_REQUIRED = ("label", "seed", "scenario.adversary.alpha", "scenario.adversary.mix", "deadline_met")


def read_summary(path: Path, spec: str, required: tuple[str, ...], rows: int) -> pd.DataFrame:
    """A committed summary, validated for columns and row count (guardrails 20, 31)."""
    if not path.exists():
        raise FileNotFoundError(f"{spec} summary is not committed: {path.relative_to(REPO_ROOT)}")
    df = pd.read_parquet(path)
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"{spec} summary lacks columns: {sorted(missing)}")
    if len(df) != rows:
        raise ValueError(f"{spec} summary has {len(df)} rows, expected {rows}")
    return df


def _check_complete(df: pd.DataFrame, spec: str, grid: tuple[str, ...], cells: int) -> None:
    """Every grid cell has ten distinct seeds 1..10 and exactly ten rows."""
    grouped = df.groupby(list(grid), dropna=False)
    seeds = grouped.seed.nunique()
    sizes = grouped.size()
    if len(seeds) != cells or not bool((seeds == SEEDS).all()) or not bool((sizes == SEEDS).all()):
        raise ValueError(f"{spec} summary grid is incomplete: {len(seeds)} cells, seeds {seeds.tolist()}")
    if sorted(int(s) for s in df.seed.unique()) != list(range(1, SEEDS + 1)):
        raise ValueError(f"{spec} summary seeds are {sorted(int(s) for s in df.seed.unique())}")


def load_r01() -> pd.DataFrame:
    """The 1,200 R01 runs: eight systems, three loads, five holder budgets and ten seeds."""
    df = read_summary(R01_SUMMARY, "R01", R01_REQUIRED, 1200)
    if set(df.label) != set(SYSTEM_ORDER):
        raise ValueError(f"R01 labels are {sorted(set(df.label))}")
    if {float(x) for x in df["scenario.load.rate_mult"].unique()} != set(LOADS):
        raise ValueError(f"R01 loads are {sorted(df['scenario.load.rate_mult'].unique())}")
    k = df["voss.keys.max_holders"]
    if {int(x) for x in k.dropna().unique()} != {2, 4, 8, 16}:
        raise ValueError(f"R01 budgets are {sorted(k.dropna().unique())}")
    if int(k.isna().sum()) != 240:
        raise ValueError(f"R01 unbounded rows are {int(k.isna().sum())}, expected 240")
    out = df.assign(budget=k.fillna(-1).astype(int))
    _check_complete(out, "R01", ("scenario.load.rate_mult", "budget", "label"), 15 * 8)
    return out


def load_r03() -> pd.DataFrame:
    """The valid 1,440 R03 runs (eight systems); invalid ``trusted_hosts`` rows are checked and excluded."""
    df = read_summary(R03_SUMMARY, "R03", R03_REQUIRED, 1620)
    if set(df.label) != {*SYSTEM_ORDER, "trusted_hosts"}:
        raise ValueError(f"R03 labels are {sorted(set(df.label))}")
    if {int(x) for x in df["scenario.workers"].unique()} != set(WORKERS):
        raise ValueError(f"R03 workers are {sorted(df['scenario.workers'].unique())}")
    if {float(x) for x in df["scenario.load.rate_mult"].unique()} != set(LOADS):
        raise ValueError(f"R03 loads are {sorted(df['scenario.load.rate_mult'].unique())}")
    if {float(x) for x in df["scenario.churn.graceful_frac"].unique()} != set(NOTICES):
        raise ValueError(f"R03 notice shares are {sorted(df['scenario.churn.graceful_frac'].unique())}")
    grid = ("scenario.workers", "scenario.load.rate_mult", "scenario.churn.graceful_frac", "label")
    _check_complete(df, "R03", grid, 162)
    bad = df[df.label.eq("trusted_hosts")]
    if len(bad) != 180 or not bool(bad.deadline_met.eq(0).all()) or not bool(bad.censored.eq(1).all()):
        raise ValueError("R03 trusted_hosts is no longer uniformly invalid (0 deadlines met, 100% censored)")
    out = df[df.label.isin(SYSTEM_ORDER)].copy()
    _check_complete(out, "R03 valid rows", grid, 18 * 8)
    return out


def _mix_name(value: Any) -> str:
    """The one active strategy name in an R04 mix mapping."""
    if not isinstance(value, dict):
        raise ValueError(f"R04 mix is not a mapping: {value!r}")
    names = sorted(str(k) for k, v in value.items() if v is not None)
    if len(names) != 1:
        raise ValueError(f"R04 mix has {len(names)} active strategies: {value!r}")
    return names[0]


def load_r04() -> pd.DataFrame:
    """The 480 R04 runs: four policies, three drop shares, four mixes and ten seeds, each exactly once."""
    df = read_summary(R04_SUMMARY, "R04", R04_REQUIRED, 480)
    if set(df.label) != set(DROP_NAMES):
        raise ValueError(f"R04 labels are {sorted(set(df.label))}")
    if {float(x) for x in df["scenario.adversary.alpha"].unique()} != set(ALPHAS):
        raise ValueError(f"R04 drop shares are {sorted(df['scenario.adversary.alpha'].unique())}")
    out = df.assign(mix=df["scenario.adversary.mix"].map(_mix_name))
    if out.mix.nunique() != 4:
        raise ValueError(f"R04 mixes are {sorted(out.mix.unique())}")
    if (
        int(out.groupby(["label", "scenario.adversary.alpha", "mix", "seed"]).size().max()) != 1
        or len(out.groupby(["label", "scenario.adversary.alpha", "mix", "seed"])) != 480
    ):
        raise ValueError("R04 grid does not have exactly one row per policy x share x mix x seed")
    _check_complete(out, "R04", ("label", "scenario.adversary.alpha", "mix"), 4 * 3 * 4)
    return out


def mean_ci(values: pd.Series, label: str) -> tuple[float, float, float]:
    """Mean and 95% percentile bootstrap interval over seeds (docs/architecture/06-experiments.md §6)."""
    x = values.to_numpy(dtype=float)
    n = len(x)
    idx = stream(0, "analysis.bootstrap", label, n).integers(0, n, size=(BOOTSTRAP, n))
    boot = x[idx].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return float(x.mean()), float(lo), float(hi)
