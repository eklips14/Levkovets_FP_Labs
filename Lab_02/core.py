"""Чисте ядро ЛР2, варіант 5: конвеєр формування спортивного рейтингу."""

from collections.abc import Callable, Iterable
from functools import reduce
from itertools import islice
from typing import TypedDict


class Athlete(TypedDict, total=False):
    """Запис спортсмена. Поля best_result, avg_result і points з'являються після обробки."""

    id: int
    name: str
    category: str
    results: list[float]
    best_result: float
    avg_result: float
    points: float


class Stats(TypedDict):
    """Результат reduce-агрегації."""

    count: int
    sum_points: float
    avg_points: float


Stage = Callable[[Iterable[Athlete]], Iterable[Athlete]]


def compose(*funcs: Stage) -> Stage:
    """Композиція справа наліво: compose(f, g)(x) == f(g(x))."""

    def composed(records: Iterable[Athlete]) -> Iterable[Athlete]:
        """Пропускає записи через усі етапи, починаючи з останнього."""
        return reduce(lambda acc, f: f(acc), reversed(funcs), records)

    return composed


def pipe(*funcs: Stage) -> Stage:
    """Композиція зліва направо: pipe(f, g)(x) == g(f(x))."""
    return compose(*reversed(funcs))


def normalize_names() -> Stage:
    """Приводить імена до вигляду Title Case."""

    def normalize(a: Athlete) -> Athlete:
        """Повертає новий запис з нормалізованим ім'ям."""
        return {**a, "name": str(a.get("name", "")).strip().title()}

    return lambda recs: map(normalize, recs)


def with_scores() -> Stage:
    """Додає кращий і середній результат та бали як їхнє середнє."""

    def add_scores(a: Athlete) -> Athlete:
        """Повертає новий запис з best_result, avg_result і points."""
        results = a.get("results", [])
        best = float(max(results, default=0.0))
        avg = float(sum(results)) / len(results) if results else 0.0
        return {**a, "best_result": best, "avg_result": avg, "points": (best + avg) / 2}

    return lambda recs: map(add_scores, recs)


def apply_category_bonus(category: str, factor: float) -> Stage:
    """Множить points на коефіцієнт бонусу для вибраної категорії."""

    def bonus(a: Athlete) -> Athlete:
        """Повертає новий запис з урахуванням бонусу категорії."""
        points = a.get("points", 0.0)
        if a.get("category") == category:
            return {**a, "points": points * factor}
        return {**a, "points": points}

    return lambda recs: map(bonus, recs)


def admitted(min_results: int) -> Stage:
    """Відбирає допущених спортсменів, які мають не менше min_results спроб."""
    return lambda recs: filter(lambda a: len(a.get("results", [])) >= min_results, recs)


def sort_by_points_desc() -> Stage:
    """Сортує за points спадно, при рівності за id зростанням."""
    return lambda recs: sorted(
        recs, key=lambda a: (-a.get("points", 0.0), a.get("id", 0))
    )


def take(n: int) -> Stage:
    """Бере перші n записів."""
    return lambda recs: list(islice(recs, max(n, 0)))


def reduce_stats(records: Iterable[Athlete]) -> Stats:
    """Обчислює count, sum_points та avg_points однією згорткою reduce."""
    count, total = reduce(
        lambda acc, a: (acc[0] + 1, acc[1] + a.get("points", 0.0)),
        records,
        (0, 0.0),
    )
    return {
        "count": count,
        "sum_points": total,
        "avg_points": total / count if count else 0.0,
    }


def build_pipeline(
    *,
    top_n: int = 3,
    category: str = "junior",
    factor: float = 1.1,
    min_results: int = 3,
) -> Stage:
    """Збирає конвеєр через compose: нормалізація, бали, бонус, допуск, Top-N."""
    return compose(
        take(top_n),
        sort_by_points_desc(),
        admitted(min_results),
        apply_category_bonus(category, factor),
        with_scores(),
        normalize_names(),
    )
