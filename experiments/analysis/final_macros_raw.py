"""Macros for the raw-log central-cell latency and episode statistics (docs/validation/raw-figure-stats.md;
WRITING_SPEC.md §8).

Latency statistics are means over the ten seeds of the per-run values in ``results/raw_figures/latency_runs``;
episode counts and durations are means over seeds, while mean episode length and missed-inside share are pooled
ratios over the ten seeds, matching the data note. VOSS and the best baseline at the central cell (hybrid
histogram) are reported explicitly, with min/max across the eight systems.
"""

from __future__ import annotations

from experiments.analysis.final_book import MacroBook, two_sig_value
from experiments.analysis.final_data import SYSTEM_NAMES
from experiments.analysis.final_raw import EpisodeStats, episode_stats, latency_stats

EPISODE_METRICS = (
    ("Episodes", "episodes_per_seed", "episodes per seed"),
    ("Duration", "duration_per_seed", "episode duration per seed (s)"),
    ("MeanLength", "mean_length_s", "mean episode length (s)"),
    ("MissedInsidePct", "missed_inside_pct", "missed deadlines inside episodes (%)"),
)


def _add_latency(book: MacroBook) -> None:
    stats = latency_stats()
    for label, prefix in (("voss", "Voss"), ("hybrid_histogram", "Hybrid")):
        s = stats[label]
        name = "VOSS" if label == "voss" else "Hybrid histogram"
        book.add(
            f"ResLatency{prefix}CensoredPct",
            two_sig_value(s.censored_pct),
            f"{name} censored share (%) at the central cell: mean over 10 seeds of lost or rejected "
            "synchronous invocations entered at their deadline.",
        )
        book.add(
            f"ResLatency{prefix}MedianS",
            two_sig_value(s.median_s),
            f"{name} median response time (s) at the central cell: mean over 10 seeds of the per-run median.",
        )
        book.add(
            f"ResLatency{prefix}MedianSlowdown",
            two_sig_value(s.median_slowdown),
            f"{name} median slowdown (response time / warm run time) at the central cell: mean over "
            "10 seeds of the per-run median.",
        )
    book.add(
        "ResLatencyBestName",
        "Hybrid histogram",
        "Best baseline at the central cell (by deadlines met), named in results.tex.",
    )


def _add_episode_system(book: MacroBook, prefix: str, name: str, s: EpisodeStats) -> None:
    book.add(
        f"ResEpisode{prefix}Episodes",
        two_sig_value(s.episodes_per_seed),
        f"{name} episodes per seed over the ten central-cell seeds (mean of run episodes; "
        "metrics.episodes definition: 10 s windows with miss share >50%, merged per function).",
    )
    book.add(
        f"ResEpisode{prefix}Duration",
        two_sig_value(s.duration_per_seed),
        f"{name} episode duration per seed (s): mean of run episode_s; sums over functions can overlap.",
    )
    book.add(
        f"ResEpisode{prefix}MeanLength",
        two_sig_value(s.mean_length_s),
        f"{name} mean episode length (s): pooled total episode_s / pooled episodes over the ten seeds.",
    )
    book.add(
        f"ResEpisode{prefix}MissedInsidePct",
        two_sig_value(s.missed_inside_pct),
        f"{name} missed deadlines inside episodes (%): pooled missed_in_episodes / pooled missed_total "
        "over the ten seeds.",
    )


def _add_episode_range(book: MacroBook) -> None:
    stats = episode_stats()
    for suffix, attr, text in EPISODE_METRICS:
        values = {label: float(getattr(s, attr)) for label, s in stats.items()}
        low = min(values, key=lambda label: values[label])
        high = max(values, key=lambda label: values[label])
        book.add(f"ResEpisode{suffix}Min", two_sig_value(values[low]), f"Minimum across systems of {text}.")
        book.add(f"ResEpisode{suffix}Max", two_sig_value(values[high]), f"Maximum across systems of {text}.")
        book.add(f"ResEpisode{suffix}MinName", SYSTEM_NAMES[low], f"System attaining the minimum of {text}.")
        book.add(f"ResEpisode{suffix}MaxName", SYSTEM_NAMES[high], f"System attaining the maximum of {text}.")


def add_raw(book: MacroBook) -> None:
    """Add raw-log central-cell latency and episode macros to the macro book."""
    book.start("Central-cell latency figure (seeds 1-10, raw logs)")
    _add_latency(book)
    stats = episode_stats()
    book.start("Central-cell episode statistics (eight systems, seeds 1-10, raw logs)")
    _add_episode_system(book, "Voss", "VOSS", stats["voss"])
    _add_episode_system(book, "Hybrid", "Hybrid histogram", stats["hybrid_histogram"])
    book.add(
        "ResEpisodeBestName",
        "Hybrid histogram",
        "Best baseline at the central cell (by deadlines met), named in results.tex.",
    )
    _add_episode_range(book)
