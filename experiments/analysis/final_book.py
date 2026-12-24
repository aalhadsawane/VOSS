"""Macro book helpers shared by the final result generators (WRITING_SPEC.md §2, §8).

``MacroBook`` keeps new macros ordered by section with their definitions, so ``macros.tex`` and
``RESULTS_MACROS.md`` are emitted from the same values. ``fmt_plain`` formats table values and
``two_sig_value`` keeps large mean counts out of scientific notation in macros.
"""

from __future__ import annotations

import math

Value = float | int | str


class MacroBook:
    """Ordered new macros with their definitions, grouped into markdown sections."""

    def __init__(self) -> None:
        self.values: dict[str, Value] = {}
        self.definitions: dict[str, str] = {}
        self.sections: list[tuple[str, list[str]]] = []

    def start(self, title: str) -> None:
        self.sections.append((title, []))

    def add(self, name: str, value: Value, definition: str) -> None:
        if name in self.values:
            raise ValueError(f"duplicate result macro: {name}")
        self.values[name] = value
        self.definitions[name] = definition
        self.sections[-1][1].append(name)


def add_triplet(book: MacroBook, name: str, values: tuple[float, float, float], definition: str) -> None:
    """Add a mean/difference macro and its lower and upper 95% interval macros."""
    book.add(name, values[0], definition)
    book.add(f"{name}Lo", values[1], f"Lower bound of the 95% interval for {name}.")
    book.add(f"{name}Hi", values[2], f"Upper bound of the 95% interval for {name}.")


def scaled(triple: tuple[float, float, float], scale: float = 100.0) -> tuple[float, float, float]:
    """Multiply a bootstrap estimate triplet by a unit scale."""
    return triple[0] * scale, triple[1] * scale, triple[2] * scale


def fmt_plain(x: float, digits: int = 2) -> str:
    """Two significant digits in plain notation (no exponent), for table entries."""
    if not math.isfinite(x):
        raise ValueError(f"not a finite number: {x}")
    if x == 0:
        return "0"
    magnitude = math.floor(math.log10(abs(x)))
    decimals = digits - 1 - magnitude
    value = round(x, decimals)
    if decimals <= 0:
        return f"{int(value):,}".replace(",", "{,}")
    return f"{value:.{decimals}f}"


def two_sig_value(x: float) -> float | int:
    """A two-significant-digit value; counts >= 100 become integers so ``fmt`` stays plain."""
    if x == 0 or not math.isfinite(x):
        return x
    magnitude = math.floor(math.log10(abs(x)))
    if magnitude < 2:
        return x
    step = 10 ** (magnitude - 1)
    return int(round(x / step) * step)
