"""Тести варіанта 5: рухоме середнє температур."""

from collections.abc import Iterator
from itertools import islice

import pytest

from temperatures import (
    Reading,
    averages_by_window,
    first_above,
    first_average_above,
    first_n_above,
    numbered,
    simulated_temperatures,
    smoothed,
    temperature_deltas,
    until_threshold,
    warm_spell,
)

TEMPS = (18.0, 19.0, 21.0, 24.0, 26.0, 23.0, 20.0, 25.5)


def test_simulated_is_infinite_and_deterministic() -> None:
    """Тест: симульований потік повторюється з періодом і обмежується islice."""
    wave = list(islice(simulated_temperatures(20.0, 5.0, 4), 8))
    assert wave == [20.0, 25.0, 20.0, 15.0, 20.0, 25.0, 20.0, 15.0]
    far = list(islice(simulated_temperatures(period=4), 1001, 1002))
    assert far == [25.0]


def test_invalid_period() -> None:
    """Тест: некоректний період - ValueError."""
    with pytest.raises(ValueError):
        simulated_temperatures(period=0)


def test_numbered() -> None:
    """Тест: нумерація вимірювань через starmap."""
    assert list(numbered([1.5, 2.5])) == [Reading(1, 1.5), Reading(2, 2.5)]
    assert list(numbered([7.0], start=0)) == [Reading(0, 7.0)]


def test_smoothed_moving_average() -> None:
    """Тест: рухоме середнє для вікна 3 з округленням."""
    assert list(smoothed(TEMPS, 3)) == [19.33, 21.33, 23.67, 24.33, 23.0, 22.83]
    assert list(smoothed(TEMPS, 1)) == list(TEMPS)


def test_smoothed_edge_cases() -> None:
    """Тест: порожнє джерело, k більше за довжину, некоректне k."""
    assert list(smoothed([], 2)) == []
    assert list(smoothed(TEMPS, 9)) == []
    with pytest.raises(ValueError):
        smoothed(TEMPS, 0)


def test_temperature_deltas() -> None:
    """Тест: зміни між сусідніми вимірюваннями."""
    assert list(temperature_deltas([10.0, 12.5, 11.0])) == [2.5, -1.5]
    assert list(temperature_deltas([10.0])) == []


def test_averages_by_window() -> None:
    """Тест: середні для кількох вікон з одного нескінченного потоку."""
    result = averages_by_window(simulated_temperatures(20.0, 5.0, 4), [2, 4], 3)
    assert result == {2: [22.5, 22.5, 17.5], 4: [20.0, 20.0, 20.0]}
    assert averages_by_window(TEMPS, [2], 0) == {2: []}


def test_first_above() -> None:
    """Тест: перше перевищення порогу через dropwhile."""
    assert first_above(TEMPS, 23.0) == Reading(4, 24.0)
    assert first_above(TEMPS, 30.0) is None
    assert first_above([], 0.0) is None
    assert first_above(simulated_temperatures(), 24.5) == Reading(6, 24.8)


def test_first_n_above() -> None:
    """Тест: перші n значень вище порогу."""
    assert first_n_above(TEMPS, 22.0, 3) == [
        Reading(4, 24.0),
        Reading(5, 26.0),
        Reading(6, 23.0),
    ]
    assert first_n_above(TEMPS, 22.0, 0) == []
    assert first_n_above(simulated_temperatures(), 40.0, 2, limit=100) == []


def test_first_average_above() -> None:
    """Тест: перше вікно із середнім вище порогу."""
    assert first_average_above(TEMPS, 3, 23.5) == Reading(3, 23.67)
    assert first_average_above(TEMPS, 3, 25.0) is None


def test_warm_spell_and_until_threshold() -> None:
    """Тест: takewhile після dropwhile і значення до порогу."""
    assert [r.value for r in warm_spell(TEMPS, 22.0)] == [24.0, 26.0, 23.0]
    assert warm_spell(TEMPS, 30.0) == []
    assert until_threshold(TEMPS, 22.0) == [18.0, 19.0, 21.0]
    assert len(until_threshold(simulated_temperatures(), 40.0, limit=50)) == 50


def test_laziness_counts_pulled_items() -> None:
    """Тест: з джерела береться рівно стільки вимірювань, скільки потрібно."""
    pulled: list[float] = []

    def sensor() -> Iterator[float]:
        """Нескінченне джерело, що запам'ятовує кожне звернення."""
        for t in simulated_temperatures(20.0, 5.0, 4):
            pulled.append(t)
            yield t

    averages = smoothed(sensor(), 3)
    assert pulled == []
    assert next(averages) == 21.67
    assert len(pulled) == 3
    pulled.clear()
    assert first_above(sensor(), 21.0) == Reading(2, 25.0)
    assert pulled == [20.0, 25.0]
