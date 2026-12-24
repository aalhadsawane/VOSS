"""T38 sensitivity macros from the R07 one-at-a-time variants (docs/REVISION_PLAN.md V12; WRITING_SPEC.md §8).

All differences are the variant minus VOSS in percentage points (positive means the variant met more deadlines
than VOSS), with 95% paired bootstrap intervals over seeds from ``paired_diff``. Min/max and counts cover the
94 variants excluding the baseline; the "excluding major" range drops the deadline-multiple and key-rotation
variants (``deadline_2``, ``deadline_10``, ``rotate_1h``, ``rotate_24h``).
"""

from __future__ import annotations

from experiments.analysis.final_book import MacroBook
from experiments.analysis.final_r07 import EXCLUDED_MAJOR, R07Stat, r07_stats


def _add_variant(book: MacroBook, prefix: str, stat: R07Stat, what: str) -> None:
    book.add(f"{prefix}", stat.mean_pct, f"{what}: mean deadlines met (%) over 10 seeds.")
    book.add(f"{prefix}Name", stat.description, f"Readable name of the {what} variant.")
    book.add(
        f"{prefix}Diff",
        stat.diff_pp,
        f"{what}: paired difference variant minus VOSS (percentage points; positive means more deadlines).",
    )
    book.add(f"{prefix}DiffLo", stat.diff_lo, f"Lower 95% bound of the paired difference for {what}.")
    book.add(f"{prefix}DiffHi", stat.diff_hi, f"Upper 95% bound of the paired difference for {what}.")


def _add_range(book: MacroBook, label: str, allowed: list[R07Stat], scope: str) -> None:
    low = min(allowed, key=lambda s: s.mean_pct)
    high = max(allowed, key=lambda s: s.mean_pct)
    book.add(f"ResSens{label}Min", low.mean_pct, f"Lowest mean deadlines met (%) over the {label} variants.")
    book.add(f"ResSens{label}MinName", low.description, f"Variant attaining ResSens{label}Min.")
    book.add(f"ResSens{label}MinDiff", low.diff_pp, f"Paired difference variant minus VOSS (pp) for ResSens{label}Min.")
    book.add(f"ResSens{label}MinDiffLo", low.diff_lo, f"Lower 95% bound for ResSens{label}MinDiff.")
    book.add(f"ResSens{label}MinDiffHi", low.diff_hi, f"Upper 95% bound for ResSens{label}MinDiff.")
    book.add(f"ResSens{label}Max", high.mean_pct, f"Highest mean deadlines met (%) over the {label} variants.")
    book.add(f"ResSens{label}MaxName", high.description, f"Variant attaining ResSens{label}Max.")
    book.add(
        f"ResSens{label}MaxDiff", high.diff_pp, f"Paired difference variant minus VOSS (pp) for ResSens{label}Max."
    )
    book.add(f"ResSens{label}MaxDiffLo", high.diff_lo, f"Lower 95% bound for ResSens{label}MaxDiff.")
    book.add(f"ResSens{label}MaxDiffHi", high.diff_hi, f"Upper 95% bound for ResSens{label}MaxDiff.")
    book.add(
        f"ResSens{label}BelowZero", sum(s.diff_hi < 0 for s in allowed), "Variants whose paired interval is below zero."
    )
    book.add(
        f"ResSens{label}AboveZero", sum(s.diff_lo > 0 for s in allowed), "Variants whose paired interval is above zero."
    )


def add_r07(book: MacroBook) -> None:
    """Add all R07 sensitivity macros with definitions."""
    stats = r07_stats()
    base = stats["voss"]
    variants = [stats[label] for label in sorted(stats) if label != "voss"]
    book.start("R07 one-at-a-time sensitivity (diff = variant minus VOSS)")
    book.add(
        "ResSensBaseline", base.mean_pct, "VOSS baseline mean deadlines met (%) at the central cell over 10 seeds."
    )
    book.add("ResSensVariants", len(variants), "Number of one-at-a-time variants excluding the VOSS baseline.")
    book.add(
        "ResSensBelowZero",
        sum(s.diff_hi < 0 for s in variants),
        "Variants whose 95% paired interval of variant minus VOSS is entirely below zero.",
    )
    book.add(
        "ResSensAboveZero",
        sum(s.diff_lo > 0 for s in variants),
        "Variants whose 95% paired interval of variant minus VOSS is entirely above zero.",
    )
    _add_variant(book, "ResSensDeadlineTwo", stats["deadline_2"], "deadline multiple 2x")
    _add_variant(book, "ResSensDeadlineTen", stats["deadline_10"], "deadline multiple 10x")
    _add_variant(book, "ResSensRotateOneHour", stats["rotate_1h"], "key rotation 1 h")
    _add_range(book, "All", variants, "all 94 one-at-a-time variants")
    kept = [stats[label] for label in sorted(stats) if label != "voss" and label not in EXCLUDED_MAJOR]
    book.add(
        "ResSensExclCount",
        len(kept),
        "Variants in ResSensExcl*: all variants except deadline_2, deadline_10, rotate_1h and rotate_24h.",
    )
    _add_range(book, "Excl", kept, "the 90 variants excluding deadline_2, deadline_10, rotate_1h and rotate_24h")
