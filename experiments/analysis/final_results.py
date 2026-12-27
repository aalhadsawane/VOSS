"""Result artifacts from the committed summaries and raw-log compact data (docs/REVISION_PLAN.md V12;
WRITING_SPEC.md §8).

This module is imported by ``experiments.analysis.results`` and writes the R01/R03/R04/audit/raw macros
(through ``results.values()``), the full holders table, the appendix and episode tables, the main and
region figures, and ``experiments/analysis/RESULTS_MACROS.md``. It never edits the summaries or raw data.
"""

from __future__ import annotations

from pathlib import Path

from voss.core.paths import REPO_ROOT

from experiments.analysis import final_figures, final_macros, final_markdown, final_tables

OUT_R01 = REPO_ROOT / "manuscript" / "generated" / "tab_r01.tex"
OUT_R03 = REPO_ROOT / "manuscript" / "generated" / "tab_r03.tex"
OUT_LOAD = REPO_ROOT / "manuscript" / "generated" / "tab_load.tex"
OUT_EPISODES = REPO_ROOT / "manuscript" / "generated" / "tab_episodes.tex"
OUT_R07 = REPO_ROOT / "manuscript" / "generated" / "tab_r07.tex"
OUT_MAIN_FIGURE = REPO_ROOT / "manuscript" / "figures" / "main.pdf"
OUT_REGION_FIGURE = REPO_ROOT / "manuscript" / "figures" / "region.pdf"
OUT_HOLDERS_FIGURE = REPO_ROOT / "manuscript" / "figures" / "holders.pdf"
OUT_LOAD_FIGURE = REPO_ROOT / "manuscript" / "figures" / "load.pdf"
OUT_FORGE_FIGURE = REPO_ROOT / "manuscript" / "figures" / "forge.pdf"
OUT_SENS_FIGURE = REPO_ROOT / "manuscript" / "figures" / "sensitivity.pdf"
OUT_MACROS_MD = REPO_ROOT / "experiments" / "analysis" / "RESULTS_MACROS.md"


def values() -> dict[str, float | int | str]:
    """New R01, R03, R04, audit-count, raw-log and utilisation macros (central/ablation stay in results)."""
    return final_macros.values()


def holders_table() -> str:
    """Full R01 central-cell holders table for all eight systems."""
    return final_tables.holders_table()


def r01_table() -> str:
    """Appendix table of every R01 grid cell for all eight systems."""
    return final_tables.r01_table()


def r03_table() -> str:
    """Appendix table of every valid R03 grid cell (trusted_hosts excluded)."""
    return final_tables.r03_table()


def load_table() -> str:
    """Method T41/T42 utilisation table by load and holder budget."""
    return final_tables.load_table()


def episodes_table() -> str:
    """T32 central-cell episode statistics table from the raw-log compact data."""
    return final_tables.episodes_table()


def r07_table() -> str:
    """T38 R07 one-at-a-time sensitivity table."""
    return final_tables.r07_table()


def macros_markdown() -> str:
    """Markdown list of each generated result macro, its rendered value and definition."""
    return final_markdown.macros_markdown()


def write() -> list[Path]:
    """Write the new tables, figures, macros markdown and return the written paths."""
    outputs = [
        (OUT_R01, r01_table()),
        (OUT_R03, r03_table()),
        (OUT_LOAD, load_table()),
        (OUT_EPISODES, episodes_table()),
        (OUT_R07, r07_table()),
        (OUT_MACROS_MD, macros_markdown()),
    ]
    for path, text in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    OUT_MAIN_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    OUT_MAIN_FIGURE.write_bytes(final_figures.main_figure())
    OUT_REGION_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    OUT_REGION_FIGURE.write_bytes(final_figures.region_figure())
    OUT_HOLDERS_FIGURE.write_bytes(final_figures.holders_figure())
    OUT_LOAD_FIGURE.write_bytes(final_figures.load_figure())
    OUT_FORGE_FIGURE.write_bytes(final_figures.forge_figure())
    OUT_SENS_FIGURE.write_bytes(final_figures.sensitivity_figure())
    return [
        OUT_R01,
        OUT_R03,
        OUT_LOAD,
        OUT_EPISODES,
        OUT_R07,
        OUT_MAIN_FIGURE,
        OUT_REGION_FIGURE,
        OUT_HOLDERS_FIGURE,
        OUT_LOAD_FIGURE,
        OUT_FORGE_FIGURE,
        OUT_SENS_FIGURE,
        OUT_MACROS_MD,
    ]
