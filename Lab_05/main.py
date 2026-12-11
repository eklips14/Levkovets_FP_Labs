"""Точка входу лабораторної роботи №5, варіант 5."""

from streams import drop, fib_stream, moving_average, naturals, sliding_window, take
from temperatures import (
    averages_by_window,
    first_above,
    first_average_above,
    first_n_above,
    simulated_temperatures,
    smoothed,
    temperature_deltas,
    warm_spell,
)

MEASUREMENTS = (17.5, 18.2, 19.0, 21.4, 23.8, 25.1, 26.3, 24.9, 22.0, 20.6)
THRESHOLD = 24.0


def run() -> None:
    """Демонструє рухоме середнє температур і базові потоки."""
    print(f"Скінченний потік вимірювань: {list(MEASUREMENTS)}")
    print(f"  рухоме середнє k=3: {list(smoothed(MEASUREMENTS, 3))}")
    print(f"  зміни між вимірюваннями: {list(temperature_deltas(MEASUREMENTS))}")
    print(f"  перше значення > {THRESHOLD}: {first_above(MEASUREMENTS, THRESHOLD)}")
    spell = [r.value for r in warm_spell(MEASUREMENTS, THRESHOLD)]
    print(f"  перший теплий період: {spell}")

    print("\nНескінченний симульований потік (період 24):")
    print(f"  перші 8 значень: {take(8, simulated_temperatures())}")
    for k, values in averages_by_window(simulated_temperatures(), [2, 4, 6], 5).items():
        print(f"  середні k={k}: {values}")
    hot = first_n_above(simulated_temperatures(), THRESHOLD, 3)
    print(f"  перші 3 значення > {THRESHOLD}: {[(r.number, r.value) for r in hot]}")
    window = first_average_above(simulated_temperatures(), 4, 23.5)
    print(f"  перше вікно k=4 із середнім > 23.5: {window}")

    print("\nБазові потоки:")
    print(f"  перші 10 Фібоначчі: {take(10, fib_stream())}")
    print(f"  пропустити 5, взяти 8: {take(8, drop(5, fib_stream()))}")
    print(f"  вікна по 3: {take(3, sliding_window(naturals(), 3))}")
    print(f"  рухоме середнє k=2: {take(4, moving_average(naturals(), 2))}")


def main() -> None:
    """Запуск демонстрації рухомого середнього температур."""
    run()


if __name__ == "__main__":
    main()
