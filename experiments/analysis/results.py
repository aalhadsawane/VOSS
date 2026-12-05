"""Result macros, tables and figures from committed experiment summaries (docs/REVISION_PLAN.md V12;
WRITING_SPEC.md §8).

Only held-out specifications whose summaries are committed on this branch are read. The development specifications
(D01a, D02_DROP, D02_FORGE) are excluded by guardrail 31, and a specification whose summary is absent or incomplete
fails instead of falling back to a partial result. R08 is the central-cell VOSS run (500 workers, holder budget 8,
middle load, ten seeds); its summary is the same run as the VOSS rows of R09. R05 is the audit grid and R06 the
ablation, both at the same central cell.

    uv run python -m experiments.analysis.results   # writes manuscript/generated/* and figures/ablation.pdf
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd
import yaml
from voss.core.paths import REPO_ROOT
from voss.core.rng import stream

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.analysis.macros import fmt, render
from experiments.analysis.paired import paired_diff

R08_SUMMARY = REPO_ROOT / "results" / "node-R08" / "summary.parquet"
R05_SUMMARY = REPO_ROOT / "results" / "R05" / "summary.parquet"
R06_SUMMARY = REPO_ROOT / "results" / "R06" / "summary.parquet"
R04_SUMMARY = REPO_ROOT / "results" / "R04" / "summary.parquet"
R08_SPEC = REPO_ROOT / "configs" / "experiments" / "R08.yaml"
OUT_MACROS = REPO_ROOT / "manuscript" / "generated" / "macros.tex"
OUT_HOLDERS = REPO_ROOT / "manuscript" / "generated" / "tab_holders.tex"
OUT_FORGE = REPO_ROOT / "manuscript" / "generated" / "tab_forge.tex"
OUT_FIGURE = REPO_ROOT / "manuscript" / "figures" / "ablation.pdf"
OUT_DROP = REPO_ROOT / "manuscript" / "figures" / "drop.pdf"
LABEL = "w500"
SEEDS = 10
BOOTSTRAP = 10_000
AUDIT_P = (0.0, 0.01, 0.05)
R08_REQUIRED = (
    "deadline_met",
    "p50_s",
    "p99_s",
    "censored",
    "utilisation",
    "warm_mb",
    "holders_mean",
    "holders_peak",
    "distinct_per_version",
    "releases_per_h",
)
R05_REQUIRED = (
    "scenario.physical_frac",
    "scenario.adversary.params.forge_p",
    "voss.audit.p",
    "wrong_answers",
    "forged_results",
    "sync_invocations",
    "deadline_met",
    "attempts_per_inv",
)
R06_REQUIRED = ("label", "deadline_met", "p50_s", "p99_s", "censored", "attempts_per_inv")
R04_REQUIRED = ("label", "seed", "scenario.adversary.alpha", "scenario.adversary.mix", "deadline_met")
DROP_NAMES = {
    "voss": "VOSS",
    "fixed_timeout": "Fixed timeout",
    "hedged": "Hedged",
    "consecutive_ejection": "Consecutive ejection",
}
ABLATION_NAMES = {
    "voss": "VOSS",
    "no_warm": "no warm sandboxes",
    "backup_off": "no backup attempts",
    "sync_first_off": "synchronous not first",
    "survival_blind": "pool-mean survival",
    "homogeneous": "one speed per machine",
    "reliability_blind": "no reliability model",
    "binary": "binary deadline probability",
    "drop_estimate_off": "fixed drop estimate",
}


def _read(path: Path, spec: str, required: tuple[str, ...], rows: int) -> pd.DataFrame:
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


def _overrides(spec: dict[str, Any]) -> dict[str, str]:
    """Every ``key=value`` override in a spec, including the system's own list."""
    items = [*spec.get("overrides", []), *spec["systems"][LABEL]]
    return dict(item.split("=", 1) for item in items)


def settings() -> dict[str, float]:
    """The R08 cell's worker count and holder budget, read from its specification."""
    spec = yaml.safe_load(R08_SPEC.read_text())
    over = _overrides(spec)
    return {
        "workers": int(over["scenario.workers"]),
        "holders": int(over["voss.keys.max_holders"]),
    }


def load() -> pd.DataFrame:
    """The ten R08 summaries, one per seed, validated for completeness."""
    df = _read(R08_SUMMARY, "R08", R08_REQUIRED, SEEDS)
    if set(df.label) != {LABEL}:
        raise ValueError(f"R08 summary labels are {sorted(set(df.label))}, expected {LABEL!r}")
    if sorted(int(s) for s in df.seed) != list(range(1, SEEDS + 1)):
        raise ValueError(f"R08 summary seeds are {sorted(set(df.seed))}")
    return df.sort_values("seed", kind="stable").reset_index(drop=True)


def load_audit() -> pd.DataFrame:
    """The 120 R05 runs: 12 cells (class-P share x forge probability x audit rate) and ten seeds each."""
    df = _read(R05_SUMMARY, "R05", R05_REQUIRED, 120)
    cells = ("scenario.physical_frac", "scenario.adversary.params.forge_p", "voss.audit.p")
    counts = df.groupby(list(cells)).seed.nunique()
    if len(counts) != 12 or bool((counts != SEEDS).any()):
        raise ValueError(f"R05 summary is not complete: {len(counts)} cells, seeds {counts.tolist()}")
    if set(df.label) != {"voss"}:
        raise ValueError(f"R05 summary labels are {sorted(set(df.label))}")
    return df


def load_ablation() -> pd.DataFrame:
    """The 90 R06 runs: VOSS and eight ablations, ten seeds each."""
    df = _read(R06_SUMMARY, "R06", R06_REQUIRED, 90)
    counts = df.groupby("label").seed.nunique()
    if len(counts) != 9 or bool((counts != SEEDS).any()) or "voss" not in counts.index:
        raise ValueError(f"R06 summary is not complete: {len(counts)} labels, seeds {counts.to_dict()}")
    return df


def load_drop() -> pd.DataFrame:
    """The 480 R04 runs: four failure policies x three drop shares x four mixes x ten seeds."""
    df = _read(R04_SUMMARY, "R04", R04_REQUIRED, 480)
    counts = df.groupby(["label", "scenario.adversary.alpha"]).seed.nunique()
    if len(counts) != 12 or bool((counts != SEEDS).any()):
        raise ValueError(f"R04 summary is not complete: {len(counts)} cells, seeds {counts.tolist()}")
    if set(df.label) != set(DROP_NAMES):
        raise ValueError(f"R04 summary labels are {sorted(set(df.label))}")
    return df


def _mean_ci(values: pd.Series, label: str) -> tuple[float, float, float]:
    """Mean and 95% percentile bootstrap interval over seeds (docs/architecture/06-experiments.md §6)."""
    x = values.to_numpy(dtype=float)
    n = len(x)
    idx = stream(0, "analysis.bootstrap", label, n).integers(0, n, size=(BOOTSTRAP, n))
    boot = x[idx].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return float(x.mean()), float(lo), float(hi)


def central_values() -> dict[str, float | int | str]:
    """Macros for the completed central cell; every number is a mean over the ten seeds unless stated."""
    df, cfg = load(), settings()
    deadline, deadline_lo, deadline_hi = _mean_ci(df.deadline_met, "R08.deadline")
    return {
        "ResCentralWorkers": int(cfg["workers"]),
        "ResCentralBudget": int(cfg["holders"]),
        "ResCentralSeeds": len(df),
        "ResCentralDeadlineMet": deadline * 100.0,
        "ResCentralDeadlineMetLo": deadline_lo * 100.0,
        "ResCentralDeadlineMetHi": deadline_hi * 100.0,
        "ResCentralMedianS": float(df.p50_s.mean()),
        "ResCentralTailS": float(df.p99_s.mean()),
        "ResCentralCensoredPct": float(df.censored.mean()) * 100.0,
        "ResCentralUtilPct": float(df.utilisation.mean()) * 100.0,
        "ResCentralHoldersMean": float(df.holders_mean.mean()),
        "ResCentralHoldersPeak": int(df.holders_peak.max()),
        "ResCentralDistinctPerVersion": float(df.distinct_per_version.mean()),
        "ResCentralReleasesPerH": float(df.releases_per_h.mean()),
        "ResCentralWarmGib": round(float(df.warm_mb.mean()) / 1024.0, -1),
    }


def _audit_keyed(df: pd.DataFrame, p: float) -> pd.DataFrame:
    """Rows of one audit rate indexed by (class-P share, forge probability, seed), so seeds pair."""
    d = df[df["voss.audit.p"].eq(p)].copy()
    d["key"] = (
        d["scenario.physical_frac"].astype(str)
        + "|"
        + d["scenario.adversary.params.forge_p"].astype(str)
        + "|"
        + d.seed.astype(str)
    )
    return d.set_index("key")


def _audit_rate(df: pd.DataFrame, p: float, col: str) -> float:
    """Mean over runs of ``col`` per 1,000 synchronous invocations at audit rate ``p``."""
    d = df[df["voss.audit.p"].eq(p)]
    return float((d[col] / d.sync_invocations * 1000.0).mean())


def audit_values() -> dict[str, float]:
    """Macros for the audit grid: forged-answer rates and paired changes against no audit."""
    df = load_audit()
    out: dict[str, float] = {
        "ResAuditWrongZeroPerK": round(_audit_rate(df, 0.0, "wrong_answers"), -1),
        "ResAuditWrongOnePerK": _audit_rate(df, 0.01, "wrong_answers"),
        "ResAuditWrongFivePerK": _audit_rate(df, 0.05, "wrong_answers"),
    }
    for p, suffix in ((0.01, "One"), (0.05, "Five")):
        deadline = paired_diff(
            _audit_keyed(df, 0.0).deadline_met, _audit_keyed(df, p).deadline_met, f"R05.deadline.{p}"
        )
        attempts = paired_diff(
            _audit_keyed(df, 0.0).attempts_per_inv, _audit_keyed(df, p).attempts_per_inv, f"R05.attempts.{p}"
        )
        out[f"ResAuditDeadlineDiff{suffix}"] = deadline.value * 100.0
        out[f"ResAuditDeadlineDiff{suffix}Lo"] = deadline.lo * 100.0
        out[f"ResAuditDeadlineDiff{suffix}Hi"] = deadline.hi * 100.0
        out[f"ResAuditAttemptsDiff{suffix}"] = attempts.value
        out[f"ResAuditAttemptsDiff{suffix}Lo"] = attempts.lo
        out[f"ResAuditAttemptsDiff{suffix}Hi"] = attempts.hi
    return out


def ablation_values() -> dict[str, float]:
    """Macros for the three ablations whose paired interval excludes zero."""
    df = load_ablation()
    base = df[df.label.eq("voss")].set_index("seed").deadline_met
    out: dict[str, float] = {}
    for label, name in (("no_warm", "NoWarm"), ("backup_off", "Backup"), ("sync_first_off", "SyncFirst")):
        est = paired_diff(base, df[df.label.eq(label)].set_index("seed").deadline_met, f"R06.{label}")
        if est.hi >= 0:
            raise ValueError(f"R06 {label} no longer reduces deadlines met")
        out[f"ResAblation{name}Drop"] = -est.value * 100.0
        out[f"ResAblation{name}DropLo"] = -est.hi * 100.0
        out[f"ResAblation{name}DropHi"] = -est.lo * 100.0
    return out


def values() -> dict[str, float | int | str]:
    """All result macros: central cell, audit and ablation."""
    return {**central_values(), **audit_values(), **ablation_values()}


def holders_table() -> str:
    """The completed VOSS row of the key-holder table; the remaining systems keep the table's to-do marker."""
    v = central_values()
    rows = [
        "% Generated by experiments.analysis.results; do not edit.",
        "System & Holders mean & Holders peak & Distinct per version & Releases/h & Warm memory (GiB) \\\\",
        "\\midrule",
        f"\\voss{{}} & {fmt(v['ResCentralHoldersMean'])} & {fmt(v['ResCentralHoldersPeak'])} & "
        f"{fmt(v['ResCentralDistinctPerVersion'])} & {fmt(v['ResCentralReleasesPerH'])} & "
        f"{fmt(v['ResCentralWarmGib'])} \\\\",
        "\\bottomrule",
    ]
    return "\n".join(rows) + "\n"


def _rate(x: float) -> str:
    """A rate per 1,000 with two significant digits, without scientific notation in a table."""
    if x >= 100:
        return fmt(round(x, -1))
    if x >= 1:
        return fmt(round(x))
    return fmt(x)


def forge_table() -> str:
    """The measured rows of the forge table: answers and results per 1,000 invocations, and deadlines met."""
    df = load_audit()
    rows = [
        "% Generated by experiments.analysis.results; do not edit.",
        "Class-P share (\\%) & Forge probability & Audit $p$ (\\%) & Forged answers / 1,000 & "
        "Forged results / 1,000 & Deadlines met (\\%) \\\\",
        "\\midrule",
    ]
    cells = ("scenario.physical_frac", "scenario.adversary.params.forge_p", "voss.audit.p")
    for (frac, forge, p), d in df.groupby(list(cells), sort=True):
        rows.append(
            f"{fmt(frac * 100)} & {fmt(forge)} & {fmt(p * 100)} & "
            f"{_rate(float((d.wrong_answers / d.sync_invocations * 1000.0).mean()))} & "
            f"{_rate(float((d.forged_results / d.sync_invocations * 1000.0).mean()))} & "
            f"{fmt(float(d.deadline_met.mean() * 100.0))} \\\\"
        )
    rows.append("\\bottomrule")
    return "\n".join(rows) + "\n"


def ablation_figure() -> bytes:
    """A horizontal bar chart of deadlines met with 95% intervals, one bar per variant."""
    df = load_ablation()
    stats = []
    for label, name in ABLATION_NAMES.items():
        mean, lo, hi = _mean_ci(df[df.label.eq(label)].deadline_met, f"R06.figure.{label}")
        stats.append((name, mean * 100.0, (mean - lo) * 100.0, (hi - mean) * 100.0, label == "voss"))
    stats.sort(key=lambda row: (not row[4], -row[1]))
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, ax = plt.subplots(figsize=(3.5, 2.7))
        y = np.arange(len(stats))
        colors = ["#1f4e79" if row[4] else "#9aa7b4" for row in stats]
        ax.barh(
            y,
            [row[1] for row in stats],
            xerr=np.array([[row[2] for row in stats], [row[3] for row in stats]]),
            color=colors,
            capsize=2,
            height=0.65,
        )
        ax.set_yticks(y, [row[0] for row in stats])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Deadlines met (%)")
        ax.grid(axis="x", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    return buf.getvalue()


def drop_figure() -> bytes:
    """Grouped bars of deadlines met by drop share and failure policy, with 95% intervals over seeds."""
    df = load_drop()
    alphas = sorted(float(a) for a in df["scenario.adversary.alpha"].unique())
    stats = {}
    for label in DROP_NAMES:
        cells = []
        for alpha in alphas:
            d = df[df.label.eq(label) & df["scenario.adversary.alpha"].eq(alpha)]
            mean, lo, hi = _mean_ci(d.groupby("seed", sort=True).deadline_met.mean(), f"R04.figure.{label}.{alpha}")
            cells.append((mean * 100.0, (mean - lo) * 100.0, (hi - mean) * 100.0))
        stats[label] = cells
    colors = {"voss": "#1f4e79", "fixed_timeout": "#9aa7b4", "hedged": "#6f8fa8", "consecutive_ejection": "#c7ced6"}
    with plt.rc_context({"font.size": 8, "font.family": "serif"}):
        fig, ax = plt.subplots(figsize=(3.5, 2.6))
        x = np.arange(len(alphas))
        width = 0.18
        for i, (label, name) in enumerate(DROP_NAMES.items()):
            cells = stats[label]
            ax.bar(
                x + (i - 1.5) * width,
                [c[0] for c in cells],
                width,
                yerr=[[c[1] for c in cells], [c[2] for c in cells]],
                color=colors[label],
                label=name,
                capsize=1.5,
                error_kw={"linewidth": 0.7},
            )
        ax.set_xticks(x, [f"{a * 100:.0f}%" for a in alphas])
        ax.set_xlabel("Owners that drop results")
        ax.set_ylabel("Deadlines met (%)")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
        ax.legend(fontsize=6, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.18))
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    return buf.getvalue()


def write() -> None:
    """Write the generated result macros, table fragments and figures."""
    OUT_MACROS.parent.mkdir(parents=True, exist_ok=True)
    OUT_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    OUT_MACROS.write_text(render(values()))
    OUT_HOLDERS.write_text(holders_table())
    OUT_FORGE.write_text(forge_table())
    OUT_FIGURE.write_bytes(ablation_figure())
    OUT_DROP.write_bytes(drop_figure())


if __name__ == "__main__":
    write()
    print(
        f"wrote {OUT_MACROS.relative_to(REPO_ROOT)}, {OUT_HOLDERS.relative_to(REPO_ROOT)}, "
        f"{OUT_FORGE.relative_to(REPO_ROOT)}, {OUT_FIGURE.relative_to(REPO_ROOT)} and "
        f"{OUT_DROP.relative_to(REPO_ROOT)}"
    )
