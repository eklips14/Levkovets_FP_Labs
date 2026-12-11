"""pytest-тести ЛР7, варіант 5."""

import io
import json
from functools import partial, reduce
from operator import itemgetter, mul
from pathlib import Path

import pytest

from core import (
    age_at_least,
    best_by_country,
    clean_and_rank,
    country_is,
    filt,
    final_points,
    mapf,
    names,
    normalize,
    penalties_at_most,
    pipeline,
    sort_rank,
    team_totals,
    to_athletes,
    top_n,
    total_points,
)
from loaders import load_results
from models import Athlete, AthleteRecord

ROWS = [
    {
        "name": " olena kovalenko ",
        "country": "ukr",
        "points": 95.5,
        "penalties": 2.0,
        "age": 22,
    },
    {
        "name": "marta nowak",
        "country": "POL",
        "points": 90.0,
        "penalties": 0.0,
        "age": 19,
    },
    {
        "name": "iryna bondar",
        "country": "ukr",
        "points": 91.0,
        "penalties": 1.0,
        "age": 17,
    },
    {
        "name": "anna schmidt",
        "country": "GER",
        "points": 91.0,
        "penalties": 1.0,
        "age": 25,
    },
    {
        "name": "sofia rossi",
        "country": "ITA",
        "points": 99.0,
        "penalties": 7.0,
        "age": 15,
    },
]
CSV_TEXT = "name,country,points,penalties,age\n" + "\n".join(
    f"{r['name']},{r['country']},{r['points']},{r['penalties']},{r['age']}"
    for r in ROWS
)


def test_pipeline_order_and_empty() -> None:
    """Тест: pipeline застосовує функції зліва направо."""
    assert pipeline(3, lambda x: x + 1, lambda x: x * 2, lambda x: x + 1) == 9
    assert pipeline(5) == 5


def test_reduce_initial_value() -> None:
    """Тест: reduce з початковим значенням на порожній послідовності."""
    assert reduce(mul, [], 1) == 1
    assert total_points([]) == 0.0


def test_partial_filters() -> None:
    """Тест: partial фіксує параметри фільтрів допуску."""
    records = [normalize(r) for r in ROWS]
    adults = list(filt(partial(age_at_least, 18))(records))
    assert [r["name"] for r in adults] == [
        "Olena Kovalenko",
        "Marta Nowak",
        "Anna Schmidt",
    ]
    clean = list(filt(partial(penalties_at_most, 1.0))(records))
    assert [r["name"] for r in clean] == ["Marta Nowak", "Iryna Bondar", "Anna Schmidt"]
    ukr = list(filt(partial(country_is, " Ukr"))(records))
    assert len(ukr) == 2


def test_normalize_with_operator() -> None:
    """Тест: нормалізація рядків, типів і final_points через operator."""
    row = {
        "name": "  olena kovalenko ",
        "country": " ukr",
        "points": "95.5",
        "penalties": "2.25",
        "age": "22",
    }
    assert normalize(row) == {
        "name": "Olena Kovalenko",
        "country": "UKR",
        "points": 95.5,
        "penalties": 2.25,
        "age": 22,
        "final_points": 93.25,
    }


def test_final_points() -> None:
    """Тест: підсумковий бал дорівнює points мінус penalties."""
    assert final_points(90.0, 0.0) == 90.0
    assert final_points(88.3, 1.1) == 87.2
    assert final_points(2.0, 5.0) == -3.0


def test_sort_rank_multi_key() -> None:
    """Тест: final_points спадно, penalties зростанням, name зростанням."""
    ranked = sort_rank(map(normalize, ROWS))
    assert [r["name"] for r in ranked] == [
        "Olena Kovalenko",
        "Sofia Rossi",
        "Marta Nowak",
        "Anna Schmidt",
        "Iryna Bondar",
    ]


def test_itemgetter_multiple_keys() -> None:
    """Тест: itemgetter для кількох ключів."""
    rows = [{"a": 1, "b": 2}, {"a": 1, "b": 1}, {"a": 0, "b": 9}]
    assert sorted(rows, key=itemgetter("a", "b")) == [
        {"a": 0, "b": 9},
        {"a": 1, "b": 1},
        {"a": 1, "b": 2},
    ]


def test_clean_and_rank_top() -> None:
    """Тест: повний конвеєр з відбором допущених і Top-N."""
    result = clean_and_rank(ROWS, top=2, min_age=18, max_penalties=5.0)
    assert [r["name"] for r in result] == ["Olena Kovalenko", "Marta Nowak"]
    ukr = clean_and_rank(ROWS, top=5, country="UKR")
    assert [r["name"] for r in ukr] == ["Olena Kovalenko", "Iryna Bondar"]
    assert clean_and_rank(ROWS, top=0) == []


def test_singledispatch_all_sources(tmp_path: Path) -> None:
    """Тест: усі типи джерел (рядок, шлях, Path, файл, список) дають один результат."""
    json_file = tmp_path / "results.json"
    csv_file = tmp_path / "results.csv"
    json_file.write_text(json.dumps(ROWS), encoding="utf-8")
    csv_file.write_text(CSV_TEXT, encoding="utf-8")
    expected = clean_and_rank(ROWS, top=3)
    with json_file.open(encoding="utf-8") as jf, csv_file.open(encoding="utf-8") as cf:
        sources: list[object] = [
            json.dumps(ROWS),
            str(json_file),
            json_file,
            str(csv_file),
            csv_file,
            jf,
            cf,
            io.StringIO(CSV_TEXT),
        ]
        for src in sources:
            assert clean_and_rank(src, top=3) == expected


def test_load_list_returns_copy() -> None:
    """Тест: список словників повертається копією."""
    loaded = load_results(ROWS)
    loaded[0]["name"] = "changed"
    assert ROWS[0]["name"] == " olena kovalenko "


def test_loader_errors(tmp_path: Path) -> None:
    """Тест: непідтримувані джерела."""
    with pytest.raises(TypeError):
        load_results(42)
    with pytest.raises(ValueError):
        load_results([1, 2])
    with pytest.raises(ValueError):
        load_results('{"name": "x"}')
    bad = tmp_path / "results.txt"
    bad.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        load_results(bad)


def test_reduce_team_totals_and_attrgetter() -> None:
    """Тест: total_points і командна сума через reduce, names через attrgetter."""
    records = [normalize(r) for r in ROWS]
    assert total_points(records) == 455.5
    assert team_totals(records) == {"UKR": 183.5, "POL": 90.0, "GER": 90.0, "ITA": 92.0}
    assert names(to_athletes(records[:2])) == ["Olena Kovalenko", "Marta Nowak"]


def test_best_by_country() -> None:
    """Тест: найкращий спортсмен кожної країни."""
    best = best_by_country(to_athletes(map(normalize, ROWS)))
    assert {c: a.name for c, a in best.items()} == {
        "UKR": "Olena Kovalenko",
        "POL": "Marta Nowak",
        "GER": "Anna Schmidt",
        "ITA": "Sofia Rossi",
    }


def athlete(name: str, final: float, penalties: float) -> Athlete:
    """Скорочений конструктор Athlete для тестів."""
    return Athlete(
        name=name,
        country="UKR",
        points=final + penalties,
        penalties=penalties,
        age=20,
        final_points=final,
    )


def test_total_ordering_all_operators() -> None:
    """Тест: усі оператори порівняння."""
    low, high = athlete("A", 80.0, 1.0), athlete("B", 90.0, 2.0)
    same = athlete("A", 80.0, 1.0)
    assert low < high and low <= high and high > low and high >= low
    assert low == same and low != high and low <= same and low >= same
    assert athlete("A", 85.0, 2.0) < athlete("A", 85.0, 1.0) < athlete("B", 85.0, 1.0)


def test_ordering_with_other_types() -> None:
    """Тест: для чужих типів повертається NotImplemented."""
    a = athlete("A", 80.0, 1.0)
    assert (a == 5) is False
    assert a.__lt__(5) is NotImplemented
    with pytest.raises(TypeError):
        _ = a < 5


def test_sorted_max_and_hash() -> None:
    """Тест: sorted, max та узгоджений хеш."""
    athletes = [
        athlete("B", 85.0, 1.0),
        athlete("A", 80.0, 0.0),
        athlete("C", 95.0, 3.0),
    ]
    assert [a.name for a in sorted(athletes)] == ["A", "B", "C"]
    assert max(athletes).name == "C"
    assert len({athlete("A", 80.0, 1.0), athlete("A", 80.0, 1.0)}) == 1


def test_top_n_helper() -> None:
    """Тест: top_n з від'ємним і великим n."""
    records: list[AthleteRecord] = [normalize(r) for r in ROWS]
    assert top_n(-1)(records) == []
    assert len(top_n(100)(records)) == len(records)
    assert list(mapf(lambda r: r["age"])(records[:2])) == [22, 19]
