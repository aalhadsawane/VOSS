"""R07 one-at-a-time sensitivity variants: validation, readable names and paired statistics.

Reads ``results/R07/summary.parquet`` (95 labels x 10 seeds = 950 rows) and validates its labels
against ``configs/experiments/R07.yaml`` and its 10 ``voss`` rows against the R01 central-cell VOSS runs.
Each variant is named from its override in the R07 systems list. Paired differences are
variant minus VOSS (percentage points; positive means the variant met more deadlines than VOSS), with
95% percentile bootstrap intervals over seeds via ``paired_diff``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import yaml
from voss.core.paths import REPO_ROOT

from experiments.analysis.final_data import SEEDS, load_r01
from experiments.analysis.paired import paired_diff

R07_SUMMARY = REPO_ROOT / "results" / "R07" / "summary.parquet"
R07_CONFIG = REPO_ROOT / "configs" / "experiments" / "R07.yaml"
EXCLUDED_MAJOR = ("deadline_2", "deadline_10", "rotate_1h", "rotate_24h")
R07_REQUIRED = ("label", "seed", "deadline_met")
VOSS_MATCH_COLS = (
    "run",
    "deadline_met",
    "p50_s",
    "p99_s",
    "censored",
    "utilisation",
    "warm_mb",
    "holders_mean",
    "holders_peak",
    "releases_per_h",
    "distinct_per_version",
    "episodes",
    "episode_s",
    "attempts_per_inv",
    "sync_invocations",
)
SPECIAL_NAMES = {
    "voss": "VOSS baseline",
    "no_conformal": "Conformal quantiles off",
    "no_admission": "Admission off",
    "survival_km": "Kaplan-Meier survival",
    "cache_lru": "LRU disk cache",
    "no_hdd": "Hard-disk tier off",
    "no_freshness": "Freshness check off",
    "fleet_milkyway": "MilkyWay fleet mix",
    "fleet_node02": "reference machine only",
    "deadline_2": "Deadline multiple 2x",
    "deadline_10": "Deadline multiple 10x",
    "idem_0": "share that may run twice 0",
    "idem_05": "share that may run twice 0.5",
    "rotate_1h": "Key rotation 1 h",
    "rotate_24h": "Key rotation 24 h",
    "cert_lo": "certificate 450 s, re-attestation 300 s",
    "cert_hi": "certificate 2700 s, re-attestation 1800 s",
}
PARAM_NAMES = {
    "voss.router.T_dispatch": ("Router dispatch timer", " s"),
    "voss.router.max_resends": ("Max router resends", ""),
    "voss.placer.window_s": ("Batching window", " s"),
    "voss.predictor.forgetting": ("Forgetting factor", ""),
    "voss.admission.eps": ("Admission epsilon", ""),
    "voss.admission.defer_s": ("asynchronous deferral", " s"),
    "voss.models.refit_s": ("Survival refit period", " s"),
    "voss.models.cusum_h": ("change-point threshold", ""),
    "voss.planner.replan_tolerance": ("Replan tolerance", ""),
    "voss.planner.min_rate": ("Min provisioned rate", " /s"),
    "voss.planner.horizon_factor": ("Horizon factor", ""),
    "voss.planner.max_parallel_prepares": ("Parallel prepares", ""),
    "voss.planner.T_linger": ("Warm linger", " s"),
    "voss.planner.scenarios": ("Failure scenarios", ""),
    "voss.scheduler.heartbeat_s": ("Heartbeat period", " s"),
    "voss.scheduler.stale_after_s": ("Stale timeout", " s"),
    "voss.scheduler.max_attempts": ("Max attempts", ""),
    "voss.scheduler.no_candidate_retry_s": ("No-candidate retry", " s"),
    "voss.scheduler.view_refresh_s": ("worker view refresh", " s"),
    "voss.detection.quantile": ("Detection quantile", ""),
    "voss.detection.probe_timeout_s": ("Probe timeout", " s"),
    "voss.detection.suspect_streak": ("Suspect streak", ""),
    "voss.detection.suspect_s": ("Suspect period", " s"),
    "voss.planner.params.w_max": ("Warm sandboxes/worker", ""),
    "voss.planner.T_plan": ("Provisioning period", " s"),
    "voss.planner.max_plan_workers": ("Planned workers", ""),
    "voss.planner.hot_top_k": ("Hot tenants", ""),
    "voss.planner.hot_fn_k": ("Hot functions", ""),
    "voss.scheduler.retry_backoff_s": ("Retry backoff", " s"),
    "voss.worker.m_base_mb": ("Image reserve", " MB"),
    "voss.cost.tts_cv": ("Time-to-start CV", ""),
    "voss.cost.overdue_frac": ("Overdue hold share", ""),
    "voss.keepalive_hist.min_samples": ("Histogram min samples", ""),
    "voss.keepalive_hist.oob_max": ("histogram out-of-range limit", ""),
    "scenario.envelope.cpu_frac": ("CPU share", ""),
    "scenario.envelope.mem_frac": ("Memory share", ""),
    "voss.models.omission_prior": ("drop prior", ""),
    "voss.models.omission_pessimistic": ("drop prior after change", ""),
    "voss.models.cusum_k": ("change-point drift", ""),
}


@dataclass(frozen=True)
class R07Stat:
    """One R07 variant: readable name, mean deadlines met and paired difference (variant - VOSS)."""

    label: str
    description: str
    mean_pct: float
    diff_pp: float
    diff_lo: float
    diff_hi: float


def _spec_systems() -> dict[str, list[str]]:
    if not R07_CONFIG.exists():
        raise FileNotFoundError(f"R07 specification is missing: {R07_CONFIG.relative_to(REPO_ROOT)}")
    spec = yaml.safe_load(R07_CONFIG.read_text())
    systems = spec.get("systems")
    if not isinstance(systems, dict) or len(systems) != 95:
        raise ValueError(f"R07 systems list has {len(systems) if isinstance(systems, dict) else 'no'} labels")
    return {str(k): [str(item) for item in v] for k, v in systems.items()}


def _num(value: Any) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int | float):
        return f"{value:g}"
    return str(value)


def _format_override(raw: str) -> str:
    value = yaml.safe_load(raw)
    if isinstance(value, list):
        return "(" + ", ".join(_num(v) for v in value) + ")"
    return _num(value)


def _describe(label: str, overrides: list[str]) -> str:
    if label in SPECIAL_NAMES:
        return SPECIAL_NAMES[label]
    rest = [item for item in overrides if not item.startswith("voss.planner.name=")]
    if len(rest) != 1 or "=" not in rest[0]:
        raise ValueError(f"R07 variant {label!r} has unexpected overrides: {overrides}")
    key, raw = rest[0].split("=", 1)
    if key not in PARAM_NAMES:
        raise ValueError(f"R07 variant {label!r} needs a readable name for override {key}")
    name, unit = PARAM_NAMES[key]
    return f"{name} {_format_override(raw)}{unit}"


def variant_descriptions() -> dict[str, str]:
    """Readable one-line name for every R07 label, derived from its override in R07.yaml."""
    systems = _spec_systems()
    return {label: _describe(label, overrides) for label, overrides in systems.items()}


def load_r07() -> pd.DataFrame:
    """The 950 R07 runs, validated against the config labels, seeds and the R01 central VOSS rows."""
    if not R07_SUMMARY.exists():
        raise FileNotFoundError(f"R07 summary is not committed: {R07_SUMMARY.relative_to(REPO_ROOT)}")
    df = pd.read_parquet(R07_SUMMARY)
    missing = set(R07_REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"R07 summary lacks columns: {sorted(missing)}")
    if len(df) != 950:
        raise ValueError(f"R07 summary has {len(df)} rows, expected 950")
    labels = {str(x) for x in df.label.unique()}
    config_labels = set(_spec_systems())
    if labels != config_labels:
        raise ValueError(f"R07 labels differ from config: extra={sorted(labels - config_labels)}")
    if len(labels) != 95:
        raise ValueError(f"R07 summary has {len(labels)} labels, expected 95")
    if sorted(int(s) for s in df.seed.unique()) != list(range(1, SEEDS + 1)):
        raise ValueError(f"R07 seeds are {sorted(int(s) for s in df.seed.unique())}")
    counts = df.groupby("label").seed.nunique()
    sizes = df.groupby("label").size()
    if len(counts) != 95 or bool((counts != SEEDS).any()) or bool((sizes != SEEDS).any()):
        raise ValueError(f"R07 grid is not 95 labels x 10 seeds: {len(counts)} labels")
    if df.groupby(["label", "seed"]).size().max() != 1:
        raise ValueError("R07 summary has duplicate (label, seed) rows")
    _validate_voss_matches_r01(df)
    return df


def _validate_voss_matches_r01(df: pd.DataFrame) -> None:
    r01 = load_r01()
    central = r01[(r01["scenario.load.rate_mult"] == 4.4) & (r01.budget == 8) & r01.label.eq("voss")]
    central = central.sort_values("seed").reset_index(drop=True)
    voss = df[df.label.eq("voss")].sort_values("seed").reset_index(drop=True)
    for col in VOSS_MATCH_COLS:
        if col in df.columns and not bool((voss[col].to_numpy() == central[col].to_numpy()).all()):
            raise ValueError(f"R07 voss rows do not match R01 central VOSS in column {col}")


def r07_stats(df: pd.DataFrame | None = None) -> dict[str, R07Stat]:
    """Mean deadlines met and paired variant-minus-VOSS difference with 95% interval per label."""
    if df is None:
        df = load_r07()
    descriptions = variant_descriptions()
    base = df[df.label.eq("voss")].set_index("seed").deadline_met
    out: dict[str, R07Stat] = {}
    for label in sorted(str(x) for x in df.label.unique()):
        d = df[df.label.eq(label)].set_index("seed").sort_index().deadline_met
        mean_pct = float(d.mean() * 100.0)
        if label == "voss":
            diff, lo, hi = 0.0, 0.0, 0.0
        else:
            est = paired_diff(base, d, f"R07.variant.{label}")
            diff, lo, hi = est.value * 100.0, est.lo * 100.0, est.hi * 100.0
        out[label] = R07Stat(label, descriptions[label], mean_pct, diff, lo, hi)
    return out
