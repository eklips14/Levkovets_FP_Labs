"""Варіант 5 ЛР5: рухоме середнє температур.

Потік вимірювань обробляється ліниво через sliding_window, map/starmap,
dropwhile і takewhile. Нескінченні потоки завжди обмежуються.
"""

import math
from collections.abc import Iterable, Iterator, Sequence
from itertools import count, dropwhile, islice, starmap, takewhile, tee
from statistics import fmean
from typing import NamedTuple

from streams import sliding_window, take


class Reading(NamedTuple):
    """Одне вимірювання: порядковий номер і температура."""

    number: int
    value: float


def simulated_temperatures(
    base: float = 20.0, amplitude: float = 5.0, period: int = 24
) -> Iterator[float]:
    """Нескінченний детермінований потік температур (добове коливання)."""
    if period <= 0:
        raise ValueError("Період має бути додатним")
    return _wave(base, amplitude, period)


def _wave(base: float, amplitude: float, period: int) -> Iterator[float]:
    """Генератор значень синусоїди, округлених до 0.1 градуса."""
    for n in count():
        yield round(base + amplitude * math.sin(2 * math.pi * n / period), 1)


def numbered(temps: Iterable[float], start: int = 1) -> Iterator[Reading]:
    """Нумерує вимірювання через count і starmap."""
    return starmap(Reading, zip(count(start), temps))


def smoothed(temps: Iterable[float], k: int, digits: int = 2) -> Iterator[float]:
    """Рухоме середнє по вікнах довжини k (map над sliding_window)."""
    return map(lambda w: round(fmean(w), digits), sliding_window(temps, k))


def temperature_deltas(temps: Iterable[float]) -> Iterator[float]:
    """Зміни між сусідніми вимірюваннями (starmap над парами)."""
    return starmap(lambda a, b: round(b - a, 2), sliding_window(temps, 2))


def averages_by_window(
    temps: Iterable[float], ks: Sequence[int], n: int
) -> dict[int, list[float]]:
    """Перші n рухомих середніх для кожного розміру вікна з ks (через tee)."""
    copies = tee(temps, len(ks))
    return {k: take(n, smoothed(copy, k)) for k, copy in zip(ks, copies, strict=True)}


def first_above(
    temps: Iterable[float], threshold: float, limit: int = 10_000
) -> Reading | None:
    """Перше вимірювання, що перевищує поріг (dropwhile), або None."""
    readings = numbered(islice(temps, limit))
    return next(dropwhile(lambda r: r.value <= threshold, readings), None)


def first_n_above(
    temps: Iterable[float], threshold: float, n: int, limit: int = 10_000
) -> list[Reading]:
    """Перші n вимірювань, що перевищують поріг (серед перших limit)."""
    readings = numbered(islice(temps, limit))
    return take(n, (r for r in readings if r.value > threshold))


def first_average_above(
    temps: Iterable[float], k: int, threshold: float, limit: int = 10_000
) -> Reading | None:
    """Перше вікно, рухоме середнє якого перевищує поріг."""
    averages = numbered(islice(smoothed(temps, k), limit))
    return next(dropwhile(lambda r: r.value <= threshold, averages), None)


def warm_spell(
    temps: Iterable[float], threshold: float, limit: int = 10_000
) -> list[Reading]:
    """Перший безперервний відрізок значень вище порогу (dropwhile + takewhile)."""
    readings = numbered(islice(temps, limit))
    above = dropwhile(lambda r: r.value <= threshold, readings)
    return list(takewhile(lambda r: r.value > threshold, above))


def until_threshold(
    temps: Iterable[float], threshold: float, limit: int = 10_000
) -> list[float]:
    """Значення до першого перевищення порогу (takewhile)."""
    return list(takewhile(lambda t: t <= threshold, islice(temps, limit)))
