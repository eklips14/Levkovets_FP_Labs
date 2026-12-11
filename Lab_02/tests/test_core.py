"""pytest-тести ЛР2, варіант 5."""

from copy import deepcopy

import pytest

from core import (
    Athlete,
    admitted,
    apply_category_bonus,
    build_pipeline,
    compose,
    normalize_names,
    pipe,
    reduce_stats,
    sort_by_points_desc,
    take,
    with_scores,
)


@pytest.fixture
def athletes() -> list[Athlete]:
    """Тестові записи спортсменів."""
    return [
        {"id": 1, "name": " olha ", "category": "junior", "results": [80, 90]},
        {"id": 2, "name": "taras", "category": "senior", "results": [95, 85]},
        {"id": 3, "name": "iryna", "category": "junior", "results": [60]},
        {"id": 4, "name": "petro", "category": "senior", "results": [70, 80, 90]},
    ]


def test_top_n(athletes: list[Athlete]) -> None:
    """Тест: Top-N з бонусом категорії і фільтром допуску."""
    pipeline = build_pipeline(top_n=2, category="junior", factor=1.2, min_results=2)
    result = list(pipeline(athletes))
    assert [a["id"] for a in result] == [1, 2]
    assert result[0]["points"] == pytest.approx(105.0)
    assert result[0]["name"] == "Olha"


def test_no_mutation(athletes: list[Athlete]) -> None:
    """Тест: вхідні записи не змінюються."""
    original = deepcopy(athletes)
    list(build_pipeline(top_n=3)(athletes))
    assert athletes == original
    assert all("points" not in a for a in athletes)


def test_with_scores(athletes: list[Athlete]) -> None:
    """Тест: кращий і середній результат та бали."""
    scored = {a["id"]: a for a in with_scores()(athletes)}
    assert scored[4]["best_result"] == 90.0
    assert scored[4]["avg_result"] == pytest.approx(80.0)
    assert scored[4]["points"] == pytest.approx(85.0)
    assert scored[3]["points"] == pytest.approx(60.0)


def test_reduce_stats(athletes: list[Athlete]) -> None:
    """Тест: правильність reduce-агрегації."""
    stats = reduce_stats(with_scores()(athletes))
    assert stats == {"count": 4, "sum_points": 325.0, "avg_points": 81.25}


def test_reduce_stats_empty() -> None:
    """Тест: агрегація порожнього списку."""
    assert reduce_stats([]) == {"count": 0, "sum_points": 0.0, "avg_points": 0.0}


def test_compose_order() -> None:
    """Тест: compose застосовує функції справа наліво, pipe зліва направо."""
    first = take(1)
    ordered = sort_by_points_desc()
    data: list[Athlete] = [
        {"id": 1, "points": 10.0},
        {"id": 2, "points": 20.0},
    ]
    assert [a["id"] for a in compose(first, ordered)(data)] == [2]
    assert [a["id"] for a in pipe(ordered, first)(data)] == [2]
    assert [a["id"] for a in compose(ordered, first)(data)] == [1]


def test_sort_tie_breaker() -> None:
    """Тест: при рівних балах сортування за id зростанням."""
    data: list[Athlete] = [
        {"id": 3, "points": 5.0},
        {"id": 1, "points": 5.0},
        {"id": 2, "points": 9.0},
    ]
    assert [a["id"] for a in sort_by_points_desc()(data)] == [2, 1, 3]


def test_bonus_only_selected_category(athletes: list[Athlete]) -> None:
    """Тест: бонус застосовується лише до вибраної категорії."""
    stage = compose(apply_category_bonus("senior", 2.0), with_scores())
    points = {a["id"]: a["points"] for a in stage(athletes)}
    assert points == {1: 87.5, 2: 185.0, 3: 60.0, 4: 170.0}


def test_filter_admitted(athletes: list[Athlete]) -> None:
    """Тест: фільтр допуску за мінімальною кількістю спроб."""
    assert [a["id"] for a in admitted(2)(athletes)] == [1, 2, 4]
    assert [a["id"] for a in admitted(3)(athletes)] == [4]


def test_normalize_names(athletes: list[Athlete]) -> None:
    """Тест: нормалізація імен."""
    assert [a["name"] for a in normalize_names()(athletes)] == [
        "Olha",
        "Taras",
        "Iryna",
        "Petro",
    ]


def test_take_zero_and_negative(athletes: list[Athlete]) -> None:
    """Тест: take(0) і від'ємне n дають порожній список."""
    assert take(0)(athletes) == []
    assert take(-1)(athletes) == []
