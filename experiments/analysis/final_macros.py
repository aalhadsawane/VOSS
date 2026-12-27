"""Result macros for the completed held-out grids and their definitions (docs/REVISION_PLAN.md V12;
WRITING_SPEC.md §2, §8).

All deadline values are percentages (0-100). Differences are in percentage points, with the sign defined
in each name: ``Diff`` is VOSS minus the comparison, so a negative value means VOSS met fewer deadlines.
Central and ablation macros in ``manuscript/generated/macros.tex`` are retained unchanged by
``experiments.analysis.results``; this module adds R01, R03, R04, utilisation, R05 audit and raw-log
central-cell macros, delegating the latter sections to their specialist modules.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from experiments.analysis.final_audit import add_audit
from experiments.analysis.final_book import MacroBook, add_triplet, scaled
from experiments.analysis.final_data import (
    BUDGET_WORDS,
    BUDGETS,
    LOAD_WORDS,
    LOADS,
    NOTICE_WORDS,
    SYSTEM_NAMES,
    WORKER_WORDS,
    load_r01,
    load_r03,
    load_r04,
    mean_ci,
)
from experiments.analysis.final_macros_extra import add_load, add_r04
from experiments.analysis.final_macros_r07 import add_r07
from experiments.analysis.final_macros_raw import add_raw
from experiments.analysis.paired import paired_diff

Value = float | int | str


@dataclass(frozen=True)
class CellStat:
    """One R01 grid cell: VOSS and best-baseline means with their paired difference (percentage points)."""

    load: float
    budget: int
    voss: tuple[float, float, float]
    best: tuple[float, float, float]
    best_label: str
    diff: tuple[float, float, float]


def _cell_stat(df: pd.DataFrame, load: float, budget: int, label_prefix: str) -> CellStat:
    """Deadlines met of VOSS and the best baseline in one R01 cell, with a paired seed difference."""
    d = df[(df["scenario.load.rate_mult"] == load) & (df.budget == budget)]
    means = d.groupby("label").deadline_met.mean()
    best_label = str(means.drop("voss").idxmax())
    v = d[d.label.eq("voss")].set_index("seed").deadline_met
    b = d[d.label.eq(best_label)].set_index("seed").deadline_met
    tag = f"{label_prefix}.{load}.{budget}.{best_label}"
    vci = scaled(mean_ci(v, f"{tag}.voss"))
    bci = scaled(mean_ci(b, f"{tag}.best"))
    est = paired_diff(b, v, f"{tag}.diff")
    diff = (est.value * 100.0, est.lo * 100.0, est.hi * 100.0)
    return CellStat(load, budget, vci, bci, best_label, diff)


def _r01_stats(df: pd.DataFrame) -> list[CellStat]:
    return [_cell_stat(df, load, budget, "R01.cell") for load in LOADS for budget in BUDGETS]


def _cell_name(load: float, budget: int) -> str:
    k = "unbounded" if budget < 0 else str(budget)
    return f"load {load:g}, K={k}"


def _r01_central(book: MacroBook, stat: CellStat) -> None:
    base = "R01 central cell (load 4.4, K=8), mean deadlines met (%) over 10 seeds"
    add_triplet(book, "ResMainCentralVoss", stat.voss, f"{base} for VOSS.")
    add_triplet(book, "ResMainCentralBest", stat.best, f"{base} for the best baseline.")
    book.add("ResMainCentralBestName", SYSTEM_NAMES[stat.best_label], "Best baseline at the R01 central cell.")
    definition = (
        "Paired difference in deadlines met at the R01 central cell (VOSS minus best baseline, "
        "percentage points; positive favours VOSS)."
    )
    add_triplet(book, "ResMainCentralDiff", stat.diff, definition)


def _r01_leading(book: MacroBook, stats: list[CellStat]) -> None:
    for stat in stats:
        if stat.diff[0] <= 0:
            continue
        suffix = LOAD_WORDS[stat.load] + BUDGET_WORDS[stat.budget]
        cell = _cell_name(stat.load, stat.budget)
        add_triplet(
            book,
            f"ResMainLead{suffix}Voss",
            stat.voss,
            f"R01 cell {cell}: mean deadlines met (%) over 10 seeds for VOSS.",
        )
        best_def = (
            f"R01 cell {cell}: mean deadlines met (%) over 10 seeds for the best baseline "
            f"({SYSTEM_NAMES[stat.best_label]})."
        )
        add_triplet(book, f"ResMainLead{suffix}Best", stat.best, best_def)
        book.add(
            f"ResMainLead{suffix}BestName",
            SYSTEM_NAMES[stat.best_label],
            f"Best baseline in R01 cell {cell}.",
        )
        diff_def = (
            f"Paired difference in deadlines met in R01 cell {cell} (VOSS minus best baseline, "
            "percentage points; positive favours VOSS)."
        )
        add_triplet(book, f"ResMainLead{suffix}Diff", stat.diff, diff_def)


def _r01_overall(book: MacroBook, df: pd.DataFrame, stats: list[CellStat]) -> None:
    voss_rows = df[df.label.eq("voss")]
    vci = scaled(mean_ci(voss_rows.groupby("seed").deadline_met.mean(), "R01.overall.voss"))
    definitions = "Overall R01 deadlines met (%): mean over 15 (load, K) cells and 10 seeds"
    add_triplet(book, "ResMainOverallVoss", vci, f"{definitions} for VOSS.")
    means = df.groupby("label").deadline_met.mean() * 100.0
    order = means.sort_values(ascending=False).index.tolist()
    best_sys = str(means.drop("voss").idxmax())
    book.add("ResMainOverallBestName", SYSTEM_NAMES[best_sys], "Best baseline averaged over all 15 R01 cells.")
    bci = scaled(mean_ci(df[df.label.eq(best_sys)].groupby("seed").deadline_met.mean(), "R01.overall.best"))
    add_triplet(book, "ResMainOverallBest", bci, f"{definitions} for the best baseline ({SYSTEM_NAMES[best_sys]}).")
    idx = ["scenario.load.rate_mult", "budget", "seed"]
    v = voss_rows.set_index(idx).deadline_met
    b = df[df.label.eq(best_sys)].set_index(idx).deadline_met
    est = paired_diff(b, v, "R01.overall.diff")
    diff = (est.value * 100.0, est.lo * 100.0, est.hi * 100.0)
    add_triplet(
        book,
        "ResMainOverallDiff",
        diff,
        "Paired difference over all 15 R01 cells (VOSS minus best overall baseline, percentage points; "
        "positive favours VOSS).",
    )
    _r01_summary_macros(book, df, stats, order.index("voss") + 1, best_sys)


def _r01_summary_macros(book: MacroBook, df: pd.DataFrame, stats: list[CellStat], rank: int, best_sys: str) -> None:
    book.add("ResMainCells", len(stats), "Number of R01 (load, K) grid cells (3 loads x 5 budgets).")
    book.add("ResMainLeadCells", sum(s.diff[0] > 0 for s in stats), "R01 cells where VOSS has the highest mean.")
    book.add(
        "ResMainSigLeadCells",
        sum(s.diff[1] > 0 for s in stats),
        "R01 cells where VOSS's paired interval is above 0.",
    )
    book.add(
        "ResMainSigLossCells",
        sum(s.diff[2] < 0 for s in stats),
        "R01 cells where VOSS's paired interval is below 0.",
    )
    book.add("ResMainOverallRank", rank, "VOSS rank among the 8 R01 systems by mean over all 15 cells (1 is best).")
    low = min(stats, key=lambda s: s.voss[0])
    high = max(stats, key=lambda s: s.voss[0])
    book.add("ResMainVossMin", low.voss[0], "Lowest VOSS cell mean deadlines met (%) over the 15 R01 cells.")
    book.add("ResMainVossMinCellName", _cell_name(low.load, low.budget), "R01 cell with the lowest VOSS cell mean.")
    book.add("ResMainVossMax", high.voss[0], "Highest VOSS cell mean deadlines met (%) over the 15 R01 cells.")
    book.add("ResMainVossMaxCellName", _cell_name(high.load, high.budget), "R01 cell with the highest VOSS cell mean.")
    best_cells = (
        df.groupby(["scenario.load.rate_mult", "budget", "label"]).deadline_met.mean().unstack()[best_sys] * 100.0
    )
    name = SYSTEM_NAMES[best_sys]
    book.add("ResMainBestMin", float(best_cells.min()), f"Lowest cell mean deadlines met (%) of {name}.")
    book.add("ResMainBestMax", float(best_cells.max()), f"Highest cell mean deadlines met (%) of {name}.")
    worst = min(stats, key=lambda s: s.diff[0])
    book.add(
        "ResMainWorstDiff",
        worst.diff[0],
        "Largest drop in deadlines met versus the best baseline in any R01 cell (VOSS minus best, pp).",
    )
    book.add("ResMainWorstDiffCellName", _cell_name(worst.load, worst.budget), "R01 cell with ResMainWorstDiff.")


def _r01_tight(book: MacroBook, df: pd.DataFrame) -> None:
    """VOSS and the best baseline at the tightest budget K=2, averaged over the three load levels."""
    tight = df[df["budget"].eq(2)]
    per_seed = tight.groupby(["label", "seed"]).deadline_met.mean()
    v = per_seed.loc["voss"]
    means = per_seed.groupby(level="label").mean()
    best = str(means.drop("voss").idxmax())
    b = per_seed.loc[best]
    base = "R01 at the tightest holder budget K=2, averaged over the three load levels and 10 seeds"
    add_triplet(book, "ResMainTightVoss", scaled(mean_ci(v, "R01.tight.voss")), f"{base} for VOSS (%).")
    add_triplet(book, "ResMainTightBest", scaled(mean_ci(b, "R01.tight.best")), f"{base} for the best baseline (%).")
    book.add("ResMainTightBestName", SYSTEM_NAMES[best], "Best baseline averaged over the three loads at K=2.")
    est = paired_diff(b, v, "R01.tight.diff")
    add_triplet(
        book,
        "ResMainTightDiff",
        (est.value * 100.0, est.lo * 100.0, est.hi * 100.0),
        "Paired difference at K=2 averaged over three loads (VOSS minus best baseline, percentage points; "
        "positive favours VOSS).",
    )
    for label, word in (("on_demand", "OnDemand"), ("greedy_dual", "GreedyDual"), ("prereleased_keys", "KeysOnK")):
        other = per_seed.loc[label]
        d = paired_diff(other, v, f"R01.tight.diff.{label}")
        add_triplet(
            book,
            f"ResMainTightDiff{word}",
            (d.value * 100.0, d.lo * 100.0, d.hi * 100.0),
            f"Paired difference at K=2 averaged over three loads (VOSS minus {SYSTEM_NAMES[label]}, "
            "percentage points; positive favours VOSS).",
        )


def _r01(book: MacroBook, df: pd.DataFrame) -> None:
    stats = _r01_stats(df)
    central = next(s for s in stats if s.load == 4.4 and s.budget == 8)
    book.start("R01 holder-budget grid")
    _r01_central(book, central)
    _r01_leading(book, stats)
    _r01_overall(book, df, stats)
    _r01_tight(book, df)


@dataclass(frozen=True)
class RegionStat:
    """One R03 grid cell: VOSS, best baseline and the paired difference with its interval."""

    workers: int
    load: float
    notice: float
    voss: float
    best: float
    best_label: str
    diff: tuple[float, float, float]


def _region_suffix(workers: int, load: float, notice: float) -> str:
    return WORKER_WORDS[workers] + LOAD_WORDS[load] + NOTICE_WORDS[notice]


def _region_stats(df: pd.DataFrame) -> list[RegionStat]:
    out: list[RegionStat] = []
    keys = ["scenario.workers", "scenario.load.rate_mult", "scenario.churn.graceful_frac"]
    for (workers, load, notice), d in df.groupby(keys, sort=True):
        means = d.groupby("label").deadline_met.mean() * 100.0
        best_label = str(means.drop("voss").idxmax())
        v = d[d.label.eq("voss")].set_index("seed").deadline_met
        b = d[d.label.eq(best_label)].set_index("seed").deadline_met
        est = paired_diff(b, v, f"R03.cell.{workers}.{load}.{notice}.{best_label}")
        diff = (est.value * 100.0, est.lo * 100.0, est.hi * 100.0)
        out.append(
            RegionStat(
                int(workers),
                float(load),
                float(notice),
                float(means["voss"]),
                float(means[best_label]),
                best_label,
                diff,
            )
        )
    return sorted(out, key=lambda s: (s.workers, s.load, s.notice))


def _region_cells(book: MacroBook, stats: list[RegionStat]) -> None:
    for s in stats:
        suffix = _region_suffix(s.workers, s.load, s.notice)
        cell = f"workers={s.workers}, load={s.load:g}, notice={s.notice:g}"
        book.add(f"ResRegionVoss{suffix}", s.voss, f"R03 cell ({cell}): VOSS deadlines met (%).")
        book.add(
            f"ResRegionBest{suffix}",
            s.best,
            f"R03 cell ({cell}): best baseline ({SYSTEM_NAMES[s.best_label]}) deadlines met (%).",
        )
        book.add(f"ResRegionBestName{suffix}", SYSTEM_NAMES[s.best_label], f"Best baseline in R03 cell ({cell}).")
        book.add(
            f"ResRegionDiff{suffix}",
            s.diff[0],
            f"R03 cell ({cell}): VOSS minus best baseline deadlines met (percentage points).",
        )


def _region_overall(book: MacroBook, df: pd.DataFrame, stats: list[RegionStat]) -> None:
    voss_rows = df[df.label.eq("voss")]
    vci = scaled(mean_ci(voss_rows.groupby("seed").deadline_met.mean(), "R03.overall.voss"))
    defs = "Overall R03 deadlines met (%): mean over 18 (workers, load, notice) cells and 10 seeds"
    add_triplet(book, "ResRegionVossMean", vci, f"{defs} for VOSS.")
    means = df.groupby("label").deadline_met.mean() * 100.0
    best_sys = str(means.drop("voss").idxmax())
    book.add("ResRegionBestName", SYSTEM_NAMES[best_sys], "Best baseline averaged over all 18 valid R03 cells.")
    bci = scaled(mean_ci(df[df.label.eq(best_sys)].groupby("seed").deadline_met.mean(), "R03.overall.best"))
    add_triplet(book, "ResRegionBestMean", bci, f"{defs} for the best baseline ({SYSTEM_NAMES[best_sys]}).")
    idx = ["scenario.workers", "scenario.load.rate_mult", "scenario.churn.graceful_frac", "seed"]
    v = voss_rows.set_index(idx).deadline_met
    b = df[df.label.eq(best_sys)].set_index(idx).deadline_met
    est = paired_diff(b, v, "R03.overall.diff")
    diff = (est.value * 100.0, est.lo * 100.0, est.hi * 100.0)
    add_triplet(
        book,
        "ResRegionDiff",
        diff,
        "Paired difference over all 18 valid R03 cells (VOSS minus best overall baseline, percentage points; "
        "positive favours VOSS).",
    )
    _region_summary(book, df, stats)


def _region_summary(book: MacroBook, df: pd.DataFrame, stats: list[RegionStat]) -> None:
    book.add("ResRegionCells", len(stats), "Number of valid R03 cells (3 pools x 3 loads x 2 notices).")
    book.add("ResRegionWins", sum(s.diff[0] > 0 for s in stats), "R03 cells where VOSS has the highest mean.")
    book.add(
        "ResRegionSigLossCells",
        sum(s.diff[2] < 0 for s in stats),
        "R03 cells where the paired 95% interval of VOSS minus the best baseline is below 0.",
    )
    low = min(stats, key=lambda s: s.voss)
    high = max(stats, key=lambda s: s.voss)
    book.add("ResRegionVossMin", low.voss, "Lowest VOSS cell mean deadlines met (%) over the 18 valid R03 cells.")
    book.add("ResRegionVossMinCellName", _region_name(low), "R03 cell with the lowest VOSS cell mean.")
    book.add("ResRegionVossMax", high.voss, "Highest VOSS cell mean deadlines met (%) over the 18 valid R03 cells.")
    book.add("ResRegionVossMaxCellName", _region_name(high), "R03 cell with the highest VOSS cell mean.")
    _region_range_macros(book, stats)
    v = df[df.label.eq("voss")]
    keys = ["scenario.workers", "scenario.load.rate_mult", "seed"]
    no = v[v["scenario.churn.graceful_frac"].eq(0.0)].set_index(keys).deadline_met
    yes = v[v["scenario.churn.graceful_frac"].eq(0.5)].set_index(keys).deadline_met
    notice = paired_diff(no, yes, "R03.notice.voss")
    add_triplet(
        book,
        "ResRegionNoticeDiffVoss",
        (notice.value * 100.0, notice.lo * 100.0, notice.hi * 100.0),
        "Paired difference in VOSS deadlines met between notice=0.5 and notice=0 (percentage points).",
    )


def _region_range_macros(book: MacroBook, stats: list[RegionStat]) -> None:
    book.add(
        "ResRegionBestMin",
        min(s.best for s in stats),
        "Lowest per-cell best-baseline mean deadlines met (%) in R03.",
    )
    book.add(
        "ResRegionBestMax",
        max(s.best for s in stats),
        "Highest per-cell best-baseline mean deadlines met (%) in R03.",
    )
    book.add(
        "ResRegionDiffMin",
        min(s.diff[0] for s in stats),
        "Most negative VOSS minus best-baseline cell difference (pp).",
    )
    book.add(
        "ResRegionDiffMax",
        max(s.diff[0] for s in stats),
        "Least negative VOSS minus best-baseline cell difference (pp).",
    )
    best_cell = max(stats, key=lambda s: s.best)
    book.add(
        "ResRegionMaxAny",
        best_cell.best,
        "Highest mean deadlines met (%) in any valid R03 cell by any system.",
    )
    book.add("ResRegionMaxAnyName", _region_name(best_cell), "One R03 cell attaining ResRegionMaxAny.")


def _region_name(s: RegionStat) -> str:
    return f"{s.workers} workers, load {s.load:g}, notice {s.notice:g}"


def _r03(book: MacroBook, df: pd.DataFrame) -> None:
    stats = _region_stats(df)
    book.start("R03 operating region (valid cells only; trusted_hosts excluded)")
    _region_cells(book, stats)
    _region_overall(book, df, stats)


def build_new() -> MacroBook:
    """Load the committed summaries and build all new result macros with their definitions."""
    r01 = load_r01()
    r03 = load_r03()
    r04 = load_r04()
    book = MacroBook()
    _r01(book, r01)
    _r03(book, r03)
    add_r04(book, r04)
    add_load(book, r01)
    add_audit(book)
    add_raw(book)
    add_r07(book)
    return book


def values() -> dict[str, Value]:
    """All new macros without the existing central, audit and ablation macros."""
    return build_new().values
