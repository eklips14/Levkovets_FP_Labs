"""Тести декораторів @rate_limit, @timed, @count_calls та їх композиції."""

import inspect
from collections.abc import Callable

import pytest

from closures import make_counter, make_manual_clock, make_memory_sink
from decorators import RateLimitExceeded, count_calls, rate_limit, timed


def fake_clock(*ticks: float) -> Callable[[], float]:
    """Детермінований годинник, що повертає задані значення по черзі."""
    values = iter(ticks)
    return lambda: next(values)


def test_rate_limit_allows_up_to_max_calls() -> None:
    """Тест: max_calls викликів проходять, наступний - RateLimitExceeded."""
    clock, _ = make_manual_clock()

    @rate_limit(3, 60.0, clock=clock)
    def ping(x: int) -> int:
        """Повертає аргумент."""
        return x

    assert [ping(1), ping(2), ping(x=3)] == [1, 2, 3]
    with pytest.raises(RateLimitExceeded) as info:
        ping(4)
    assert info.value.name == "ping"
    assert info.value.retry_after == pytest.approx(60.0)


def test_rate_limit_window_boundary() -> None:
    """Тест: виклик перед межею вікна відхилено, рівно на межі - дозволено."""
    clock, advance = make_manual_clock()

    @rate_limit(1, 10.0, clock=clock)
    def tick() -> str:
        """Повертає мітку."""
        return "ok"

    assert tick() == "ok"
    advance(9.75)
    with pytest.raises(RateLimitExceeded) as info:
        tick()
    assert info.value.retry_after == pytest.approx(0.25)
    advance(0.25)
    assert tick() == "ok"


def test_sliding_and_fixed_strategies_differ() -> None:
    """Тест: на межі фіксованого вікна можливий сплеск, у ковзному - ні."""
    clock, advance = make_manual_clock()

    @rate_limit(2, 10.0, clock=clock, strategy="sliding")
    def sliding() -> None:
        """Ковзне вікно."""

    @rate_limit(2, 10.0, clock=clock, strategy="fixed")
    def fixed() -> None:
        """Фіксоване вікно."""

    sliding()
    fixed()
    advance(9.0)
    sliding()
    fixed()
    advance(1.0)
    fixed()
    fixed()
    sliding()
    with pytest.raises(RateLimitExceeded):
        sliding()


def test_rate_limit_does_not_call_function_and_logs() -> None:
    """Тест: відхилений виклик не доходить до функції і логується."""
    clock, _ = make_manual_clock()
    write, history = make_memory_sink()
    calls = make_counter()

    @rate_limit(1, 5.0, clock=clock, logger=write)
    def work() -> int:
        """Рахує реальні виклики."""
        return calls()

    assert work() == 1
    with pytest.raises(RateLimitExceeded):
        work()
    assert history() == ("[rate_limit] work rejected, retry in 5.000 s",)
    assert calls() == 2


def test_rate_limit_separate_state_per_function() -> None:
    """Тест: кожна функція має власний лімітер."""
    clock, _ = make_manual_clock()
    limit = rate_limit(1, 1.0, clock=clock)

    @limit
    def a() -> str:
        """Функція a."""
        return "a"

    @limit
    def b() -> str:
        """Функція b."""
        return "b"

    assert a() + b() == "ab"
    with pytest.raises(RateLimitExceeded):
        a()


@pytest.mark.parametrize(("max_calls", "period"), [(0, 1.0), (1, 0.0)])
def test_rate_limit_invalid_parameters(max_calls: int, period: float) -> None:
    """Тест: некоректні параметри - ValueError ще при створенні декоратора."""
    with pytest.raises(ValueError):
        rate_limit(max_calls, period)


def test_timed_uses_clock_and_logger() -> None:
    """Тест: таймінг без реального часу."""
    write, history = make_memory_sink()

    @timed("work", unit="ms", logger=write, clock=fake_clock(0.0, 0.012345))
    def work(x: int) -> int:
        """Квадрат числа."""
        return x * x

    assert work(5) == 25
    assert history() == ("[timed] work took 12.345 ms",)


def test_timed_logs_on_exception() -> None:
    """Тест: час логується навіть якщо функція кинула виняток."""
    write, history = make_memory_sink()

    @timed(unit="s", logger=write, clock=fake_clock(1.0, 3.5))
    def boom() -> None:
        """Завжди падає."""
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        boom()
    assert history() == ("[timed] boom took 2.500 s",)


def test_count_calls_state() -> None:
    """Тест: кожна функція має власний лічильник у замиканні."""
    write, history = make_memory_sink()

    @count_calls(logger=write)
    def a() -> None:
        """Функція a."""

    @count_calls(logger=write, counter_factory=lambda: make_counter(100))
    def b() -> None:
        """Функція b."""

    a()
    a()
    b()
    assert history() == (
        "[count_calls] a call #1",
        "[count_calls] a call #2",
        "[count_calls] b call #101",
    )


@pytest.mark.parametrize(
    "decorator",
    [
        rate_limit(5, 1.0, clock=lambda: 0.0),
        timed(logger=lambda _: None),
        count_calls(logger=lambda _: None),
    ],
)
def test_wraps_preserves_metadata(
    decorator: Callable[[Callable[[int], int]], Callable[[int], int]],
) -> None:
    """Тест: __name__, __doc__ і __wrapped__ збережено."""

    def original(x: int) -> int:
        """Оригінальний докстрінг."""
        return x

    wrapped = decorator(original)
    assert wrapped.__name__ == "original"
    assert wrapped.__doc__ == "Оригінальний докстрінг."
    assert vars(wrapped)["__wrapped__"] is original
    assert inspect.unwrap(wrapped) is original


def test_decorator_order_matters() -> None:
    """Тест: порядок композиції змінює, чи рахуються відхилені виклики."""
    clock, _ = make_manual_clock()
    write_outer, outer_log = make_memory_sink()
    write_inner, inner_log = make_memory_sink()

    @count_calls(logger=write_outer)
    @rate_limit(1, 10.0, clock=clock)
    def counted_first() -> None:
        """Лічильник зовні: рахує і відхилені виклики."""

    @rate_limit(1, 10.0, clock=clock)
    @count_calls(logger=write_inner)
    def limited_first() -> None:
        """Ліміт зовні: відхилені виклики не доходять до лічильника."""

    for f in (counted_first, limited_first):
        f()
        with pytest.raises(RateLimitExceeded):
            f()
    assert len(outer_log()) == 2
    assert len(inner_log()) == 1


def test_timed_with_rate_limit_composition() -> None:
    """Тест: @timed зовні логує час і для відхиленого виклику."""
    clock, advance = make_manual_clock()
    write, history = make_memory_sink()

    @timed("job", unit="s", logger=write, clock=clock)
    @rate_limit(1, 10.0, clock=clock)
    def job() -> None:
        """Займає 2 секунди модельного часу."""
        advance(2.0)

    job()
    with pytest.raises(RateLimitExceeded):
        job()
    assert history() == ("[timed] job took 2.000 s", "[timed] job took 0.000 s")
