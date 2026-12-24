"""R04 failure-handling and T41/T42 utilisation macros (docs/REVISION_PLAN.md V12; WRITING_SPEC.md §8).

The R04 means average each seed's four drop mixes first, then bootstrap over the ten seeds; paired
differences compare VOSS with each other failure-handling policy per seed (VOSS minus other, pp).
Utilisation macros use only the VOSS rows of R01, in percent, per (load, K) cell.
"""

from __future__ import annotations

import pandas as pd

from experiments.analysis.final_book import MacroBook, add_triplet, scaled
from experiments.analysis.final_data import (
    ALPHA_WORDS,
    ALPHAS,
    BUDGET_WORDS,
    BUDGETS,
    DROP_NAMES,
    DROP_WORDS,
    LOAD_WORDS,
    LOADS,
    mean_ci,
)
from experiments.analysis.paired import paired_diff


def _drop_series(per_seed: pd.DataFrame, label: str, alpha: float) -> pd.Series:
    d = per_seed[per_seed.label.eq(label) & per_seed["scenario.adversary.alpha"].eq(alpha)]
    return d.set_index("seed").deadline_met


def add_r04(book: MacroBook, df: pd.DataFrame) -> None:
    """Add R04 means, paired differences and best-policy names."""
    book.start("R04 owners who drop work")
    keys = ["label", "scenario.adversary.alpha", "seed"]
    per_seed = df.groupby(keys).deadline_met.mean().reset_index()
    for alpha in ALPHAS:
        word = ALPHA_WORDS[alpha]
        for label in DROP_WORDS:
            vals = _drop_series(per_seed, label, alpha)
            ci = scaled(mean_ci(vals, f"R04.mean.{label}.{alpha}"))
            definition = (
                f"Deadlines met (%) for {DROP_NAMES[label]} with {alpha * 100:g}% dropping owners "
                "(mean over four mixes and ten seeds)."
            )
            add_triplet(book, f"ResDrop{DROP_WORDS[label]}{word}", ci, definition)
        _add_r04_diffs(book, per_seed, alpha, word)
        means = per_seed[per_seed["scenario.adversary.alpha"].eq(alpha)].groupby("label").deadline_met.mean()
        best = str(means.idxmax())
        book.add(
            f"ResDropBestName{word}",
            DROP_NAMES[best],
            f"Failure-handling policy with the highest mean deadlines met at {alpha * 100:g}% dropping owners.",
        )


def _add_r04_diffs(book: MacroBook, per_seed: pd.DataFrame, alpha: float, word: str) -> None:
    for label in DROP_WORDS:
        if label == "voss":
            continue
        other = _drop_series(per_seed, label, alpha)
        voss = _drop_series(per_seed, "voss", alpha)
        est = paired_diff(other, voss, f"R04.diff.{alpha}.{label}")
        definition = (
            f"Paired difference in deadlines met with {alpha * 100:g}% dropping owners "
            f"(VOSS minus {DROP_NAMES[label]}, percentage points; positive favours VOSS)."
        )
        add_triplet(
            book,
            f"ResDropDiff{DROP_WORDS[label]}{word}",
            (est.value * 100.0, est.lo * 100.0, est.hi * 100.0),
            definition,
        )


def add_load(book: MacroBook, df: pd.DataFrame) -> None:
    """Add T41/T42 pool and per-function utilisation macros from the VOSS R01 rows."""
    book.start("Method load utilisation (VOSS rows of R01)")
    voss = df[df.label.eq("voss")]
    cols = ["utilisation", "fn_util_p50", "fn_util_p95"]
    means = voss.groupby(["scenario.load.rate_mult", "budget"])[cols].mean() * 100.0
    for load in LOADS:
        for budget in BUDGETS:
            _add_load_cell(book, means, load, budget)
    for field, name, text in (
        ("utilisation", "Pool", "pool utilisation"),
        ("fn_util_p50", "FnMedian", "per-function utilisation median"),
        ("fn_util_p95", "FnTail", "per-function utilisation 95th percentile"),
    ):
        series = means[field]
        book.add(f"ResLoad{name}Min", float(series.min()), f"Minimum VOSS {text} (%) over the 15 R01 (load, K) cells.")
        book.add(f"ResLoad{name}Max", float(series.max()), f"Maximum VOSS {text} (%) over the 15 R01 (load, K) cells.")


def _add_load_cell(book: MacroBook, means: pd.DataFrame, load: float, budget: int) -> None:
    suffix = LOAD_WORDS[load] + BUDGET_WORDS[budget]
    tag = f"load={load:g}, K={'unbounded' if budget < 0 else budget}"
    row = means.loc[(load, budget)]
    book.add(f"ResLoadUtil{suffix}", float(row.utilisation), f"VOSS pool utilisation (%) in R01 at {tag}.")
    book.add(
        f"ResLoadFnMedian{suffix}",
        float(row.fn_util_p50),
        f"VOSS per-function utilisation median over functions (%) in R01 at {tag}.",
    )
    book.add(
        f"ResLoadFnTail{suffix}",
        float(row.fn_util_p95),
        f"VOSS per-function utilisation 95th percentile over functions (%) in R01 at {tag}.",
    )
