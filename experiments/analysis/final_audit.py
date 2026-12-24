"""R05 audit-grid macros and forge table (docs/REVISION_PLAN.md V12; WRITING_SPEC.md §8).

The summary rows count ``wrong_answers`` (forged answers returned) and ``forged_results``
(forged results produced) over all invocation classes after warm-up, while ``sync_invocations``
counts only synchronous invocations. Forged counts are therefore reported as mean counts per run,
never divided by synchronous invocations. ``Bound`` in the table is ``1-(1-p)^n`` at ``n`` equal to
the row's mean forged results per run; the paired deadline and attempt differences against ``p=0``
are unchanged.
"""

from __future__ import annotations

import pandas as pd
from voss.core.paths import REPO_ROOT

from experiments.analysis.final_book import MacroBook, fmt_plain, two_sig_value
from experiments.analysis.final_data import SEEDS, read_summary
from experiments.analysis.macros import fmt
from experiments.analysis.paired import paired_diff

R05_SUMMARY = REPO_ROOT / "results" / "R05" / "summary.parquet"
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
AUDIT_SUFFIXES = {0.0: "Zero", 0.01: "One", 0.05: "Five"}


def load_r05() -> pd.DataFrame:
    """The 120 R05 runs: 12 cells (class-P share x forge probability x audit rate), ten seeds each."""
    df = read_summary(R05_SUMMARY, "R05", R05_REQUIRED, 120)
    cells = ("scenario.physical_frac", "scenario.adversary.params.forge_p", "voss.audit.p")
    counts = df.groupby(list(cells)).seed.nunique()
    if len(counts) != 12 or bool((counts != SEEDS).any()):
        raise ValueError(f"R05 summary is not complete: {len(counts)} cells, seeds {counts.tolist()}")
    if set(df.label) != {"voss"}:
        raise ValueError(f"R05 summary labels are {sorted(set(df.label))}")
    if sorted(int(s) for s in df.seed.unique()) != list(range(1, SEEDS + 1)):
        raise ValueError(f"R05 summary seeds are {sorted(int(s) for s in df.seed.unique())}")
    return df


def _keyed(df: pd.DataFrame, p: float) -> pd.DataFrame:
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


def _mean_count(df: pd.DataFrame, p: float, col: str) -> int | float:
    """Mean over runs of ``col`` per run at audit rate ``p``, at two significant digits."""
    return two_sig_value(float(df[df["voss.audit.p"].eq(p)][col].mean()))


def audit_values(df: pd.DataFrame | None = None) -> dict[str, float | int | str]:
    """All R05 macros: mean forged counts per run and unchanged paired differences against p=0."""
    if df is None:
        df = load_r05()
    out: dict[str, float | int | str] = {}
    for p, suffix in AUDIT_SUFFIXES.items():
        out[f"ResAuditWrong{suffix}"] = _mean_count(df, p, "wrong_answers")
        out[f"ResAuditForged{suffix}"] = _mean_count(df, p, "forged_results")
    for p, suffix in ((0.01, "One"), (0.05, "Five")):
        deadline = paired_diff(_keyed(df, 0.0).deadline_met, _keyed(df, p).deadline_met, f"R05.deadline.{p}")
        attempts = paired_diff(_keyed(df, 0.0).attempts_per_inv, _keyed(df, p).attempts_per_inv, f"R05.attempts.{p}")
        out[f"ResAuditDeadlineDiff{suffix}"] = deadline.value * 100.0
        out[f"ResAuditDeadlineDiff{suffix}Lo"] = deadline.lo * 100.0
        out[f"ResAuditDeadlineDiff{suffix}Hi"] = deadline.hi * 100.0
        out[f"ResAuditAttemptsDiff{suffix}"] = attempts.value
        out[f"ResAuditAttemptsDiff{suffix}Lo"] = attempts.lo
        out[f"ResAuditAttemptsDiff{suffix}Hi"] = attempts.hi
    return out


def add_audit(book: MacroBook, df: pd.DataFrame | None = None) -> None:
    """Add R05 macros to the macro book with definitions for the results-macros document."""
    if df is None:
        df = load_r05()
    values = audit_values(df)
    book.start("R05 audit grid (forged counts are mean per-run counts over all invocation classes)")
    for p, suffix in AUDIT_SUFFIXES.items():
        word = f"{p * 100:g}%"
        book.add(
            f"ResAuditWrong{suffix}",
            values[f"ResAuditWrong{suffix}"],
            f"Mean forged answers returned per run at audit p={word} over the four class-P/forge cells and "
            "10 seeds (all invocation classes; not a rate per synchronous invocation).",
        )
        book.add(
            f"ResAuditForged{suffix}",
            values[f"ResAuditForged{suffix}"],
            f"Mean forged results produced per run at audit p={word} over the four class-P/forge cells and "
            "10 seeds (all invocation classes; not a rate per synchronous invocation).",
        )
    for suffix, word in (("One", "1%"), ("Five", "5%")):
        book.add(
            f"ResAuditDeadlineDiff{suffix}",
            values[f"ResAuditDeadlineDiff{suffix}"],
            f"Paired change in deadlines met at audit p={word} versus p=0 (percentage points).",
        )
        book.add(f"ResAuditDeadlineDiff{suffix}Lo", values[f"ResAuditDeadlineDiff{suffix}Lo"], "Lower 95% bound.")
        book.add(f"ResAuditDeadlineDiff{suffix}Hi", values[f"ResAuditDeadlineDiff{suffix}Hi"], "Upper 95% bound.")
        book.add(
            f"ResAuditAttemptsDiff{suffix}",
            values[f"ResAuditAttemptsDiff{suffix}"],
            f"Paired change in attempts per invocation at audit p={word} versus p=0.",
        )
        book.add(f"ResAuditAttemptsDiff{suffix}Lo", values[f"ResAuditAttemptsDiff{suffix}Lo"], "Lower 95% bound.")
        book.add(f"ResAuditAttemptsDiff{suffix}Hi", values[f"ResAuditAttemptsDiff{suffix}Hi"], "Upper 95% bound.")


def forge_table(df: pd.DataFrame | None = None) -> str:
    """R05 forge table: mean counts per run, analytic bound at that count, and deadlines met."""
    if df is None:
        df = load_r05()
    rows = [
        "% Generated by experiments.analysis.results; do not edit.",
        "% R05 means over 10 seeds. Forged answers/run and forged results/run count all invocation classes.",
        "% Bound = 1-(1-p)^n (%) with n = that row's mean forged results per run (analytic detection bound).",
        "Class-P share (\\%) & Forge probability & Audit $p$ (\\%) & Forged answers / run & "
        "Forged results / run & Bound $1-(1-p)^n$ (\\%) & Deadlines met (\\%) \\\\",
        "\\midrule",
    ]
    cells = ("scenario.physical_frac", "scenario.adversary.params.forge_p", "voss.audit.p")
    for (frac, forge, p), d in df.groupby(list(cells), sort=True):
        forged = float(d.forged_results.mean())
        bound = 100.0 * (1.0 - (1.0 - float(p)) ** forged) if p > 0 else 0.0
        rows.append(
            f"{fmt(frac * 100)} & {fmt(forge)} & {fmt(p * 100)} & "
            f"{fmt_plain(float(d.wrong_answers.mean()))} & {fmt_plain(forged)} & "
            f"{fmt(bound)} & {fmt(float(d.deadline_met.mean() * 100.0))} \\\\"
        )
    rows.append("\\bottomrule")
    return "\n".join(rows) + "\n"
