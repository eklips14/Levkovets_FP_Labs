"""Точка входу лабораторної роботи №7, варіант 5."""

from pathlib import Path

from core import (
    best_by_country,
    clean_and_rank,
    mapf,
    normalize,
    pipeline,
    team_totals,
    to_athletes,
    total_points,
)
from loaders import load_results

DATA_DIR = Path(__file__).parent


def run() -> None:
    """Демонструє конвеєр, singledispatch і total_ordering."""
    json_path = DATA_DIR / "sample_data.json"
    csv_path = DATA_DIR / "sample_data.csv"

    print("Top-3 допущених спортсменів: вік від 16, штраф до 5.0 (JSON):")
    for a in clean_and_rank(json_path, top=3):
        print(
            f"  {a['name']:<18} {a['country']}  {a['points']:>5}"
            f" - {a['penalties']:<3} = {a['final_points']}"
        )

    print("\nTop-2 збірної UKR (CSV, шлях рядком):")
    for a in clean_and_rank(str(csv_path), top=2, country="ukr"):
        print(f"  {a['name']:<18} {a['final_points']}")

    same = clean_and_rank(json_path, top=5) == clean_and_rank(csv_path, top=5)
    print(f"\nJSON і CSV дають однаковий результат: {same}")

    records = pipeline(json_path, load_results, mapf(normalize), list)
    athletes = to_athletes(records)
    print(f"Сума підсумкових балів: {total_points(records)}")
    print("Командний залік (reduce):")
    for team, score in sorted(team_totals(records).items(), key=lambda t: -t[1]):
        print(f"  {team}: {score}")
    print(f"Найкращий спортсмен (max за total_ordering): {max(athletes).name}")
    for team, athlete in sorted(best_by_country(athletes).items()):
        print(f"  найкращий у збірній {team}: {athlete.name}")
    olena, anna = athletes[0], athletes[1]
    print(f"{olena.name} > {anna.name}: {olena > anna}")


def main() -> None:
    """Запуск демонстрації functools та operator."""
    run()


if __name__ == "__main__":
    main()
