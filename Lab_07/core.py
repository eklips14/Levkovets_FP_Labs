"""Конвеєр ЛР7, варіант 5: partial + reduce + operator над результатами змагань."""

from collections.abc import Callable, Iterable, Mapping
from functools import partial, reduce
from itertools import islice
from operator import add, attrgetter, itemgetter, methodcaller, sub
from typing import Any

from loaders import load_results
from models import Athlete, AthleteRecord

get_name = itemgetter("name")
get_country = itemgetter("country")
get_points = itemgetter("points")
get_penalties = itemgetter("penalties")
get_age = itemgetter("age")
get_final = itemgetter("final_points")
strip = methodcaller("strip")
to_title = methodcaller("title")
to_upper = methodcaller("upper")


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    """Пропускає значення через функції зліва направо (functools.reduce)."""
    return reduce(lambda acc, f: f(acc), funcs, value)


def mapf(fn: Callable[[Any], Any]) -> Callable[[Iterable[Any]], Iterable[Any]]:
    """map із зафіксованою функцією (partial)."""
    return partial(map, fn)


def filt(pred: Callable[[Any], bool]) -> Callable[[Iterable[Any]], Iterable[Any]]:
    """filter із зафіксованим предикатом (partial)."""
    return partial(filter, pred)


def final_points(points: float, penalties: float) -> float:
    """Підсумковий бал: points мінус penalties (operator.sub)."""
    return round(float(sub(points, penalties)), 2)


def normalize(row: Mapping[str, object]) -> AthleteRecord:
    """Очищує рядки, приводить типи й обчислює final_points."""
    points = float(str(get_points(row)))
    penalties = float(str(get_penalties(row)))
    return {
        "name": to_title(strip(str(get_name(row)))),
        "country": to_upper(strip(str(get_country(row)))),
        "points": points,
        "penalties": penalties,
        "age": int(str(get_age(row))),
        "final_points": final_points(points, penalties),
    }


def age_at_least(min_age: int, athlete: AthleteRecord) -> bool:
    """Спортсмен досяг мінімального віку допуску."""
    return athlete["age"] >= min_age


def penalties_at_most(max_penalties: float, athlete: AthleteRecord) -> bool:
    """Штрафні бали не перевищують ліміт допуску."""
    return athlete["penalties"] <= max_penalties


def country_is(country: str, athlete: AthleteRecord) -> bool:
    """Спортсмен представляє країну."""
    return athlete["country"] == country.strip().upper()


def sort_rank(records: Iterable[AthleteRecord]) -> list[AthleteRecord]:
    """Сортує: final_points спадно, penalties зростанням, name зростанням."""
    by_name = sorted(records, key=get_name)
    by_penalties = sorted(by_name, key=get_penalties)
    return sorted(by_penalties, key=get_final, reverse=True)


def top_n(n: int) -> Callable[[Iterable[AthleteRecord]], list[AthleteRecord]]:
    """Бере перші n записів."""
    return lambda records: list(islice(records, max(n, 0)))


def clean_and_rank(
    src: object,
    top: int = 3,
    *,
    min_age: int = 16,
    max_penalties: float = 5.0,
    country: str | None = None,
) -> list[AthleteRecord]:
    """Завантажує, нормалізує, відбирає допущених, сортує і повертає Top-N."""
    filters = [
        filt(partial(age_at_least, min_age)),
        filt(partial(penalties_at_most, max_penalties)),
    ]
    if country is not None:
        filters.append(filt(partial(country_is, country)))
    result: list[AthleteRecord] = pipeline(
        src, load_results, mapf(normalize), *filters, sort_rank, top_n(top)
    )
    return result


def to_athletes(records: Iterable[AthleteRecord]) -> list[Athlete]:
    """Перетворює записи на об'єкти Athlete."""
    return list(map(Athlete.from_record, records))


def total_points(records: Iterable[AthleteRecord]) -> float:
    """Сума підсумкових балів через reduce."""
    return round(reduce(add, map(get_final, records), 0.0), 2)


def team_totals(records: Iterable[AthleteRecord]) -> dict[str, float]:
    """Командна сума final_points за країнами через reduce."""
    return reduce(
        lambda acc, r: {
            **acc,
            get_country(r): round(acc.get(get_country(r), 0.0) + get_final(r), 2),
        },
        records,
        dict[str, float](),
    )


def best_by_country(athletes: Iterable[Athlete]) -> dict[str, Athlete]:
    """Найкращий спортсмен кожної країни (reduce + порівняння total_ordering)."""
    get = attrgetter("country")
    return reduce(
        lambda acc, a: {**acc, get(a): max(acc.get(get(a), a), a)},
        athletes,
        dict[str, Athlete](),
    )


def names(athletes: Iterable[Athlete]) -> list[str]:
    """Імена спортсменів через attrgetter."""
    return list(map(attrgetter("name"), athletes))
