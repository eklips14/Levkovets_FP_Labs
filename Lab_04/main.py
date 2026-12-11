"""Точка входу лабораторної роботи №4, варіант 5."""

import sys
import time
from collections.abc import Callable
from functools import partial

from algorithms import fib, fib_iter, fib_naive, quicksort
from merge_sort import (
    is_sorted,
    merge_sort,
    merge_sort_cached,
    merge_sort_iter,
    merge_sort_pure,
    random_list,
    recursion_depth,
)

SAMPLE = [38, 27, 43, 3, 9, 82, 10, 3]
SIZES = (100, 1_000, 10_000, 100_000)
SORTS: tuple[Callable[[list[int]], list[int]], ...] = (
    merge_sort,
    merge_sort_iter,
    quicksort,
    sorted,
)


def measure(fn: Callable[[], object], repeat: int = 1) -> float:
    """Повертає час виконання в мілісекундах."""
    start = time.perf_counter()
    for _ in range(repeat):
        fn()
    return (time.perf_counter() - start) * 1000 / repeat


def run() -> None:
    """Демонструє merge sort і порівняння рекурсії, ітерації та мемоізації."""
    print(f"Вхід:                {SAMPLE}")
    print(f"merge_sort:          {merge_sort(SAMPLE)}")
    print(f"merge_sort_iter:     {merge_sort_iter(SAMPLE)}")
    print(f"merge_sort_pure:     {list(merge_sort_pure(SAMPLE))}")
    print(f"вхід не змінився:    {SAMPLE == [38, 27, 43, 3, 9, 82, 10, 3]}")

    print("\nЧас сортування, мс:")
    print(f"{'n':>8} | {'merge_sort':>10} | {'iter':>10} | {'quick':>10} | sorted")
    for n in SIZES:
        data = random_list(n)
        repeat = max(1, 10_000 // n)
        times = [measure(partial(f, data), repeat) for f in SORTS]
        row = " | ".join(f"{t:>10.2f}" for t in times[:3])
        print(f"{n:>8} | {row} | {times[3]:.2f}")

    print(f"\nЛіміт рекурсії CPython: {sys.getrecursionlimit()}")
    print(f"Глибина merge_sort для n=100000: {recursion_depth(100_000)}")
    try:
        merge_sort_pure(random_list(3000))
    except RecursionError:
        print("merge_sort_pure(3000): RecursionError (рекурсивне злиття)")
    print(f"merge_sort_iter(3000): {is_sorted(merge_sort_iter(random_list(3000)))}")

    periodic = tuple([5, 3, 8, 1] * 1024)
    merge_sort_cached.cache_clear()
    t_plain = measure(lambda: merge_sort(periodic))
    t_memo = measure(lambda: merge_sort_cached(periodic))
    print(f"\nПеріодичний масив з {len(periodic)} елементів:")
    print(f"  без кешу: {t_plain:.2f} мс, з lru_cache: {t_memo:.2f} мс")
    print(f"  {merge_sort_cached.cache_info()}")
    merge_sort_cached.cache_clear()
    print(f"  після cache_clear(): {merge_sort_cached.cache_info()}")

    print(f"\nfib(25): naive {measure(lambda: fib_naive(25)):.2f} мс, ", end="")
    fib.cache_clear()
    print(f"lru_cache {measure(lambda: fib(25)):.3f} мс, ", end="")
    print(f"iter {measure(lambda: fib_iter(25)):.3f} мс")


def main() -> None:
    """Запуск демонстрації сортування злиттям."""
    run()


if __name__ == "__main__":
    main()
