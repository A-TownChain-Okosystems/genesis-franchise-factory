"""Deterministic clock primitives for GFF.

Runtime boundaries may inject a trusted UTC clock. Core domain objects use a
monotonic logical clock by default so IDs, events, and tests are reproducible.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

Clock = Callable[[], float]


@dataclass
class DeterministicClock:
    """A monotonic, deterministic clock for domain-level timestamps."""

    start: float = 0.0
    step: float = 1.0
    _next: float = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.step <= 0:
            raise ValueError("clock step must be positive")
        self._next = self.start

    def __call__(self) -> float:
        current = self._next
        self._next += self.step
        return current
