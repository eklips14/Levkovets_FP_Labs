"""Параметризовані декоратори ЛР6, варіант 5: @rate_limit, @timed, @count_calls."""

import functools
import time
from collections.abc import Callable
from typing import Literal, ParamSpec, TypeVar

from closures import (
    Limiter,
    check_limits,
    fixed_window_limiter,
    make_counter,
    sliding_window_limiter,
)

P = ParamSpec("P")
R = TypeVar("R")


class RateLimitExceeded(RuntimeError):
    """Перевищено допустиму кількість викликів у часовому вікні."""

    def __init__(self, name: str, retry_after: float) -> None:
        """Зберігає ім'я функції і час до наступного дозволеного виклику."""
        super().__init__(f"{name}: ліміт вичерпано, повтор через {retry_after:.3f} с")
        self.name = name
        self.retry_after = retry_after


def rate_limit(
    max_calls: int,
    period: float,
    *,
    clock: Callable[[], float] = time.monotonic,
    strategy: Literal["sliding", "fixed"] = "sliding",
    logger: Callable[[str], None] = lambda _: None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Фабрика декоратора: не більше max_calls викликів за period секунд.

    Приклад: @rate_limit(3, 10.0, clock=fake_clock) - три виклики на 10 с.
    """
    check_limits(max_calls, period)
    factories: dict[str, Callable[[int, float, Callable[[], float]], Limiter]] = {
        "sliding": sliding_window_limiter,
        "fixed": fixed_window_limiter,
    }

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        """Кожна задекорована функція отримує власний лімітер-замикання."""
        acquire = factories[strategy](max_calls, period, clock)

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            """Пропускає виклик лише за наявності вільного слоту у вікні."""
            retry_after = acquire()
            if retry_after is not None:
                name = func.__name__
                logger(f"[rate_limit] {name} rejected, retry in {retry_after:.3f} s")
                raise RateLimitExceeded(name, retry_after)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def timed(
    label: str | None = None,
    *,
    unit: Literal["s", "ms", "us"] = "ms",
    logger: Callable[[str], None] = print,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Фабрика декоратора: логує час виконання (навіть при винятку)."""
    factor = {"s": 1.0, "ms": 1e3, "us": 1e6}[unit]

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        """Звичайний декоратор із захопленими налаштуваннями."""
        name = label or func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            """Вимірює час виклику через ін'єктований clock."""
            start = clock()
            try:
                return func(*args, **kwargs)
            finally:
                logger(f"[timed] {name} took {(clock() - start) * factor:.3f} {unit}")

        return wrapper

    return decorator


def count_calls(
    *,
    logger: Callable[[str], None] = print,
    counter_factory: Callable[[], Callable[[], int]] = make_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Фабрика декоратора: рахує виклики через замикання-лічильник."""

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        """Кожна задекорована функція отримує власний лічильник."""
        counter = counter_factory()

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            """Збільшує лічильник і викликає функцію."""
            logger(f"[count_calls] {func.__name__} call #{counter()}")
            return func(*args, **kwargs)

        return wrapper

    return decorator
