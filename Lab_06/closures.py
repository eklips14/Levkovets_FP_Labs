"""Замикання ЛР6, варіант 5: лічильник, логер, годинник і лімітери частоти."""

from collections import deque
from collections.abc import Callable

Limiter = Callable[[], float | None]
"""Лімітер повертає None, якщо виклик дозволено, або час очікування в секундах."""


def make_counter(start: int = 0) -> Callable[[], int]:
    """Лічильник викликів: стан value зберігається в замиканні через nonlocal."""
    value = start

    def inc() -> int:
        """Збільшує лічильник і повертає нове значення."""
        nonlocal value
        value += 1
        return value

    return inc


def make_logger(prefix: str, sink: Callable[[str], None]) -> Callable[[str], None]:
    """Логер з префіксом; куди писати (sink) передається як залежність."""

    def log(message: str) -> None:
        """Пише повідомлення з префіксом."""
        sink(f"[{prefix}] {message}")

    return log


def make_memory_sink() -> tuple[Callable[[str], None], Callable[[], tuple[str, ...]]]:
    """Пара замикань: запис повідомлень і читання накопиченої історії."""
    messages: list[str] = []

    def write(message: str) -> None:
        """Зберігає повідомлення."""
        messages.append(message)

    def history() -> tuple[str, ...]:
        """Повертає незмінну копію історії."""
        return tuple(messages)

    return write, history


def make_manual_clock(
    start: float = 0.0,
) -> tuple[Callable[[], float], Callable[[float], None]]:
    """Керований годинник: читання часу і зсув уперед без реального sleep."""
    now = start

    def clock() -> float:
        """Повертає поточний модельний час."""
        return now

    def advance(seconds: float) -> None:
        """Зсуває модельний час уперед."""
        nonlocal now
        if seconds < 0:
            raise ValueError("Час не може йти назад")
        now += seconds

    return clock, advance


def check_limits(max_calls: int, period: float) -> None:
    """Перевіряє параметри обмеження частоти."""
    if max_calls < 1:
        raise ValueError("max_calls має бути не меншим за 1")
    if period <= 0:
        raise ValueError("period має бути додатним")


def sliding_window_limiter(
    max_calls: int, period: float, clock: Callable[[], float]
) -> Limiter:
    """Ковзне вікно: зберігає мітки часу останніх викликів у deque."""
    check_limits(max_calls, period)
    calls: deque[float] = deque()

    def acquire() -> float | None:
        """Реєструє виклик або повертає, скільки чекати до звільнення слоту."""
        now = clock()
        while calls and now - calls[0] >= period:
            calls.popleft()
        if len(calls) < max_calls:
            calls.append(now)
            return None
        return calls[0] + period - now

    return acquire


def fixed_window_limiter(
    max_calls: int, period: float, clock: Callable[[], float]
) -> Limiter:
    """Фіксоване вікно: лічильник used скидається на початку нового вікна."""
    check_limits(max_calls, period)
    window_start: float | None = None
    used = 0

    def acquire() -> float | None:
        """Збільшує лічильник вікна або повертає час до його завершення."""
        nonlocal window_start, used
        now = clock()
        if window_start is None or now - window_start >= period:
            window_start, used = now, 0
        if used < max_calls:
            used += 1
            return None
        return window_start + period - now

    return acquire
