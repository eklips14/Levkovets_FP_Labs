"""Тести замикань: лічильник, логер, годинник і лімітери частоти."""

from collections.abc import Callable

import pytest

from closures import (
    Limiter,
    fixed_window_limiter,
    make_counter,
    make_logger,
    make_manual_clock,
    make_memory_sink,
    sliding_window_limiter,
)


def test_counter_keeps_state() -> None:
    """Тест: лічильник зберігає стан, різні лічильники незалежні."""
    a, b = make_counter(10), make_counter()
    assert [a(), a(), b()] == [11, 12, 1]


def test_logger_with_injected_sink() -> None:
    """Тест: логер пише в ін'єктований sink з префіксом."""
    write, history = make_memory_sink()
    log = make_logger("INFO", write)
    log("ready")
    log("done")
    assert history() == ("[INFO] ready", "[INFO] done")


def test_history_is_snapshot() -> None:
    """Тест: history повертає незмінну копію."""
    write, history = make_memory_sink()
    write("a")
    snapshot = history()
    write("b")
    assert snapshot == ("a",) and history() == ("a", "b")


def test_manual_clock() -> None:
    """Тест: модельний час зсувається лише вперед."""
    clock, advance = make_manual_clock(5.0)
    advance(2.5)
    assert clock() == 7.5
    with pytest.raises(ValueError):
        advance(-1.0)


def test_sliding_limiter_window_boundary() -> None:
    """Тест: слот звільняється рівно через period після найстарішого виклику."""
    clock, advance = make_manual_clock()
    acquire = sliding_window_limiter(2, 10.0, clock)
    assert acquire() is None
    advance(4.0)
    assert acquire() is None
    assert acquire() == pytest.approx(6.0)
    advance(5.75)
    assert acquire() == pytest.approx(0.25)
    advance(0.25)
    assert acquire() is None
    assert acquire() == pytest.approx(4.0)


def test_fixed_limiter_window_boundary() -> None:
    """Тест: лічильник фіксованого вікна скидається на межі вікна."""
    clock, advance = make_manual_clock()
    acquire = fixed_window_limiter(2, 10.0, clock)
    assert [acquire(), acquire()] == [None, None]
    advance(9.5)
    assert acquire() == pytest.approx(0.5)
    advance(0.5)
    assert [acquire(), acquire()] == [None, None]
    assert acquire() == pytest.approx(10.0)


def test_limiters_have_independent_state() -> None:
    """Тест: кожне замикання має власний стан."""
    clock, _ = make_manual_clock()
    first = sliding_window_limiter(1, 1.0, clock)
    second = sliding_window_limiter(1, 1.0, clock)
    assert first() is None and second() is None
    assert first() is not None


@pytest.mark.parametrize("factory", [sliding_window_limiter, fixed_window_limiter])
@pytest.mark.parametrize(("max_calls", "period"), [(0, 1.0), (1, 0.0), (2, -5.0)])
def test_invalid_limits(
    factory: Callable[[int, float, Callable[[], float]], Limiter],
    max_calls: int,
    period: float,
) -> None:
    """Тест: некоректні параметри лімітера - ValueError."""
    with pytest.raises(ValueError):
        factory(max_calls, period, lambda: 0.0)
