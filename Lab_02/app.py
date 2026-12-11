"""Оболонка ЛР2 (I/O та CLI): читання аргументів, даних і друк результатів."""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from core import Athlete, build_pipeline, reduce_stats, with_scores


def sample_athletes() -> list[Athlete]:
    """Демонстраційні дані спортсменів."""
    return [
        {
            "id": 1,
            "name": "oksana hrytsenko",
            "category": "junior",
            "results": [82, 88, 85],
        },
        {
            "id": 2,
            "name": "dmytro savchuk",
            "category": "senior",
            "results": [91, 87, 94],
        },
        {
            "id": 3,
            "name": "yaroslav tkachenko",
            "category": "junior",
            "results": [78, 90],
        },
        {
            "id": 4,
            "name": "natalia moroz",
            "category": "senior",
            "results": [89, 92, 86, 90],
        },
        {
            "id": 5,
            "name": "bohdan kravets",
            "category": "master",
            "results": [80, 84, 83],
        },
        {
            "id": 6,
            "name": "sofia romaniuk",
            "category": "junior",
            "results": [86, 89, 91],
        },
    ]


def load_athletes(path: Path) -> list[Athlete]:
    """Читає список спортсменів із JSON-файлу."""
    with path.open(encoding="utf-8") as source:
        data: list[Athlete] = json.load(source)
    return data


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    """Розбирає аргументи командного рядка."""
    parser = argparse.ArgumentParser(description="Top-N спортсменів за балами")
    parser.add_argument("--data", type=Path, default=None, help="JSON з даними")
    parser.add_argument("--top", type=int, default=3, help="кількість записів")
    parser.add_argument("--bonus-category", default="junior", help="категорія бонусу")
    parser.add_argument("--factor", type=float, default=1.1, help="коефіцієнт")
    parser.add_argument("--min-results", type=int, default=3, help="мінімум спроб")
    return parser.parse_args(argv)


def render(top: Sequence[Athlete], athletes: Sequence[Athlete]) -> None:
    """Друкує рейтинг і статистику."""
    print(
        f"{'ID':>3} {'Ім`я':<20} {'Категорія':<9} {'Кращий':>7} "
        f"{'Середній':>8} {'Бали':>7}"
    )
    for a in top:
        print(
            f"{a['id']:>3} {a['name']:<20} {a['category']:<9} "
            f"{a['best_result']:>7.1f} {a['avg_result']:>8.2f} {a['points']:>7.2f}"
        )
    stats = reduce_stats(with_scores()(athletes))
    print(
        f"\nВсі спортсмени: count={stats['count']}, "
        f"sum_points={stats['sum_points']:.2f}, avg_points={stats['avg_points']:.2f}"
    )
    top_stats = reduce_stats(top)
    print(
        f"Top-N: count={top_stats['count']}, "
        f"sum_points={top_stats['sum_points']:.2f}, "
        f"avg_points={top_stats['avg_points']:.2f}"
    )


def run(argv: Sequence[str] | None = None) -> None:
    """Запускає конвеєр з параметрами з командного рядка."""
    args = parse_args(argv)
    athletes = load_athletes(args.data) if args.data else sample_athletes()
    pipeline = build_pipeline(
        top_n=args.top,
        category=args.bonus_category,
        factor=args.factor,
        min_results=args.min_results,
    )
    render(list(pipeline(athletes)), athletes)


if __name__ == "__main__":
    run()
