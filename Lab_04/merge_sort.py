"""Варіант 5 ЛР4: сортування злиттям (merge sort) рекурсією та ітерацією.

Усі функції чисті: вхідна послідовність ніколи не змінюється,
результат - новий список або tuple.
"""

from collections.abc import Sequence
from functools import lru_cache
from itertools import pairwise
from random import Random

type Sorted = tuple[int, ...]


def merge(left: Sequence[int], right: Sequence[int]) -> list[int]:
    """Зливає дві відсортовані послідовності в НОВИЙ відсортований список."""
    out: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def merge_sort(xs: Sequence[int]) -> list[int]:
    """Чистий рекурсивний merge sort (стабільний, O(n log n)).

    База: послідовність довжини 0 або 1 вже відсортована.
    Крок: розбити навпіл, відсортувати половини рекурсивно і злити.
    """
    if len(xs) <= 1:
        return list(xs)
    mid = len(xs) // 2
    return merge(merge_sort(xs[:mid]), merge_sort(xs[mid:]))


def merge_recursive(left: Sorted, right: Sorted) -> Sorted:
    """Повністю рекурсивне злиття: глибина рекурсії дорівнює len(left)+len(right)."""
    if not left:
        return right
    if not right:
        return left
    if left[0] <= right[0]:
        return (left[0], *merge_recursive(left[1:], right))
    return (right[0], *merge_recursive(left, right[1:]))


def merge_sort_pure(xs: Sequence[int]) -> Sorted:
    """Merge sort лише на рекурсії й tuple (без циклів і локальних мутацій)."""
    if len(xs) <= 1:
        return tuple(xs)
    mid = len(xs) // 2
    return merge_recursive(merge_sort_pure(xs[:mid]), merge_sort_pure(xs[mid:]))


@lru_cache(maxsize=None)
def merge_sort_cached(xs: Sorted) -> Sorted:
    """Мемоізований merge sort: однакові підмасиви сортуються лише один раз."""
    if len(xs) <= 1:
        return xs
    mid = len(xs) // 2
    return tuple(merge(merge_sort_cached(xs[:mid]), merge_sort_cached(xs[mid:])))


def merge_sort_iter(xs: Sequence[int]) -> list[int]:
    """Ітеративний висхідний (bottom-up) merge sort без рекурсії."""
    runs = [[x] for x in xs]
    while len(runs) > 1:
        runs = [
            merge(runs[k], runs[k + 1]) if k + 1 < len(runs) else runs[k]
            for k in range(0, len(runs), 2)
        ]
    return runs[0] if runs else []


def recursion_depth(n: int) -> int:
    """Глибина рекурсії merge_sort для n елементів: 1 + ceil(log2 n)."""
    if n <= 1:
        return 1
    return 1 + recursion_depth(n - n // 2)


def is_sorted(xs: Sequence[int]) -> bool:
    """Чи послідовність відсортована за неспаданням."""
    return all(a <= b for a, b in pairwise(xs))


def random_list(n: int, seed: int = 5) -> list[int]:
    """Відтворюваний випадковий список з n цілих чисел."""
    rng = Random(seed)
    return [rng.randint(-10 * n, 10 * n) for _ in range(n)]
