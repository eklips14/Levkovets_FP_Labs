"""Тести варіанта 5: сортування злиттям."""

import random
from collections.abc import Callable, Sequence

import pytest

from algorithms import quicksort
from merge_sort import (
    is_sorted,
    merge,
    merge_recursive,
    merge_sort,
    merge_sort_cached,
    merge_sort_iter,
    merge_sort_pure,
    random_list,
    recursion_depth,
)

Sorter = Callable[[Sequence[int]], Sequence[int]]
SORTERS: list[Sorter] = [merge_sort, merge_sort_iter, merge_sort_pure]


@pytest.mark.parametrize("sorter", SORTERS)
def test_edge_cases(sorter: Sorter) -> None:
    """Тест: порожній, один елемент, дублікати, від'ємні, вже відсортований."""
    assert list(sorter([])) == []
    assert list(sorter([7])) == [7]
    assert list(sorter([2, 2, 1, 3, 2])) == [1, 2, 2, 2, 3]
    assert list(sorter([0, -5, 3, -1])) == [-5, -1, 0, 3]
    assert list(sorter([1, 2, 3, 4])) == [1, 2, 3, 4]
    assert list(sorter([4, 3, 2, 1])) == [1, 2, 3, 4]


@pytest.mark.parametrize("sorter", SORTERS)
def test_matches_sorted_and_quicksort(sorter: Sorter) -> None:
    """Тест: збіг із sorted і quicksort на випадкових даних."""
    xs = [random.randint(-1000, 1000) for _ in range(500)]
    assert list(sorter(xs)) == sorted(xs) == quicksort(xs)


@pytest.mark.parametrize("sorter", SORTERS)
def test_input_not_mutated(sorter: Sorter) -> None:
    """Тест: вхідний список не змінюється, результат - новий об'єкт."""
    xs = [5, 1, 4, 1]
    result = sorter(xs)
    assert xs == [5, 1, 4, 1]
    assert result is not xs


def test_merge_functions() -> None:
    """Тест: злиття двох відсортованих послідовностей."""
    assert merge([1, 4, 9], [2, 3, 10]) == [1, 2, 3, 4, 9, 10]
    assert merge([], [1, 2]) == [1, 2]
    assert merge_recursive((1, 3), (2,)) == (1, 2, 3)
    assert merge_recursive((), ()) == ()


def test_any_sequence_input() -> None:
    """Тест: на вхід приймається будь-яка Sequence (tuple, range)."""
    assert merge_sort((3, 1, 2)) == [1, 2, 3]
    assert merge_sort_iter(range(5, 0, -1)) == [1, 2, 3, 4, 5]
    assert merge_sort_pure(range(3)) == (0, 1, 2)


def test_large_input_and_helpers() -> None:
    """Тест: великий масив, відтворюваність random_list і is_sorted."""
    data = random_list(20_000)
    assert data == random_list(20_000)
    assert is_sorted(merge_sort(data)) and is_sorted(merge_sort_iter(data))
    assert not is_sorted([2, 1])
    assert recursion_depth(1) == 1 and recursion_depth(8) == 4


def test_cache_info_and_clear() -> None:
    """Тест: cache_info показує влучання, cache_clear очищає кеш."""
    merge_sort_cached.cache_clear()
    data = tuple([3, 1, 2, 0] * 64)
    assert list(merge_sort_cached(data)) == sorted(data)
    info = merge_sort_cached.cache_info()
    assert info.hits > 0 and info.currsize < len(data)
    merge_sort_cached.cache_clear()
    assert merge_sort_cached.cache_info().currsize == 0


def test_recursion_limit() -> None:
    """Тест: рекурсивне злиття ламається на великому n, ітеративна версія - ні."""
    data = random_list(3000)
    with pytest.raises(RecursionError):
        merge_sort_pure(data)
    assert merge_sort_iter(data) == merge_sort(data) == sorted(data)
