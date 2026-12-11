from copy import deepcopy
from typing import Callable  # noqa: UP035

import pytest

from core import (
    Booking,
    DiscountFn,
    Report,
    TaxFn,
    base_price,
    compose,
    lift_price_fn,
    make_coupon,
    make_min_nights_filter,
    make_multiplier,
    make_per_night_tax,
    make_percent_off,
    make_processor,
    make_room_tax,
    make_seasonal_discount,
    mark_cancelled,
    pipe,
    process_bookings_pure,
    seasonal_discount_rate,
    stamp_report,
    stamp_total,
    totals_by_room_type,
    tourist_tax_rate_for,
    with_pricing,
)

SEASONS = {"low": 0.20, "mid": 0.10, "high": 0.0}
RATES = {"standard": 0.01, "deluxe": 0.02, "suite": 0.03}


@pytest.fixture
def sample_bookings() -> list[Booking]:
    """Тестові дані бронювань."""
    return [
        {
            "id": 1,
            "room_type": "standard",
            "nights": 3,
            "price_per_night": 100.0,
            "status": "confirmed",
        },
        {
            "id": 2,
            "room_type": "deluxe",
            "nights": 7,
            "price_per_night": 200.0,
            "status": "confirmed",
        },
        {
            "id": 3,
            "room_type": "suite",
            "nights": 1,
            "price_per_night": 500.0,
            "status": "confirmed",
        },
        {
            "id": 4,
            "room_type": "family",
            "nights": 10,
            "price_per_night": 150.0,
            "status": "confirmed",
        },
        {
            "id": 5,
            "room_type": "standard",
            "nights": 5,
            "price_per_night": 100.0,
            "status": "cancelled",
        },
        {
            "id": 6,
            "room_type": "deluxe",
            "nights": 2,
            "price_per_night": 300.0,
            "status": "pending",
        },
    ]


def run_pure(bookings: list[Booking]) -> Report:
    """Стандартна конфігурація process_bookings_pure."""
    return process_bookings_pure(
        bookings,
        min_nights=2,
        season="low",
        season_discounts=SEASONS,
        tax_rates=RATES,
        default_tax_rate=0.015,
    )


def test_referential_transparency(sample_bookings: list[Booking]) -> None:
    """Тест: однаковий вхід дає однаковий вихід."""
    r1 = run_pure(sample_bookings)
    r2 = run_pure(sample_bookings)
    assert r1 == r2


def test_no_mutation(sample_bookings: list[Booking]) -> None:
    """Тест: вхідні дані не змінюються."""
    original = deepcopy(sample_bookings)
    run_pure(sample_bookings)
    assert sample_bookings == original


def test_result_records_are_new_objects(sample_bookings: list[Booking]) -> None:
    """Тест: результат складається з нових об'єктів."""
    result = run_pure(sample_bookings)
    inputs = {id(b) for b in sample_bookings}
    assert all(id(b) not in inputs for b in result["bookings"])
    assert all("total" not in b for b in sample_bookings)


def test_processor_no_mutation(sample_bookings: list[Booking]) -> None:
    """Тест: обробник не змінює вхідні дані."""
    original = deepcopy(sample_bookings)
    processor = make_processor(
        accept=make_min_nights_filter(0),
        apply_discount=make_seasonal_discount("low", SEASONS),
        tourist_tax=make_room_tax(RATES, default=0.015),
    )
    processor(sample_bookings)
    assert sample_bookings == original


def test_base_price() -> None:
    """Тест: базова ціна."""
    booking: Booking = {
        "id": 1,
        "room_type": "standard",
        "nights": 3,
        "price_per_night": 100.0,
        "status": "confirmed",
    }
    assert base_price(booking) == 300.0


def test_seasonal_discount_rate() -> None:
    """Тест: ставка сезонної знижки."""
    assert seasonal_discount_rate("low", SEASONS) == 0.20
    assert seasonal_discount_rate("mid", SEASONS) == 0.10
    assert seasonal_discount_rate("high", SEASONS) == 0.0
    assert seasonal_discount_rate("unknown", SEASONS) == 0.0
    assert seasonal_discount_rate("low", {}) == 0.0


def test_tourist_tax_rate_for() -> None:
    """Тест: ставка туристичного збору за типом номера."""
    assert tourist_tax_rate_for("suite", RATES, 0.015) == 0.03
    assert tourist_tax_rate_for("unknown", RATES, 0.015) == 0.015


def test_with_pricing_returns_new_dict() -> None:
    """Тест: with_pricing повертає новий словник."""
    booking: Booking = {
        "id": 1,
        "room_type": "standard",
        "nights": 3,
        "price_per_night": 100.0,
        "status": "confirmed",
    }
    priced = with_pricing(booking, base=300.0, discount=60.0, tourist_tax=2.4)
    assert priced is not booking
    assert "total" not in booking
    assert priced["total"] == pytest.approx(242.4)
    assert priced["id"] == 1


def test_process_bookings_pure_values(sample_bookings: list[Booking]) -> None:
    """Тест: правильність обчислень."""
    result = run_pure(sample_bookings)
    assert [b["id"] for b in result["bookings"]] == [1, 2, 4]
    assert result["count"] == 3

    by_id = {b["id"]: b for b in result["bookings"]}
    assert by_id[1]["total"] == pytest.approx(242.4)
    assert by_id[2]["discount"] == pytest.approx(280.0)
    assert by_id[2]["total"] == pytest.approx(1142.4)
    assert by_id[4]["total"] == pytest.approx(1218.0)

    assert result["revenue"] == pytest.approx(242.4 + 1142.4 + 1218.0)


def test_callable_policies(sample_bookings: list[Booking]) -> None:
    """Тест: перевірка Callable-політик."""
    accept = lambda b: b["status"] == "confirmed" and base_price(b) >= 500
    apply_discount: DiscountFn = lambda b, p: p * 0.9
    tourist_tax: TaxFn = lambda b, p: p * 0.2

    processor = make_processor(
        accept=accept, apply_discount=apply_discount, tourist_tax=tourist_tax
    )
    result = processor(sample_bookings)

    assert [b["id"] for b in result["bookings"]] == [2, 3, 4]
    expected = sum(b * 0.9 * 1.2 for b in (1400.0, 500.0, 1500.0))
    assert result["revenue"] == pytest.approx(expected)


def test_processor_matches_pure_version(sample_bookings: list[Booking]) -> None:
    """Тест: фабрика дає той самий результат, що й чиста функція."""
    processor = make_processor(
        accept=make_min_nights_filter(2),
        apply_discount=make_seasonal_discount("low", SEASONS),
        tourist_tax=make_room_tax(RATES, default=0.015),
    )
    assert processor(sample_bookings) == run_pure(sample_bookings)


def test_swapping_policy_changes_only_that_part(
    sample_bookings: list[Booking],
) -> None:
    """Тест: заміна однієї політики не впливає на інші."""
    accept = make_min_nights_filter(2)
    discount = make_seasonal_discount("mid", SEASONS)
    percent = make_processor(
        accept=accept,
        apply_discount=discount,
        tourist_tax=make_room_tax(RATES, 0.015),
    )
    per_night = make_processor(
        accept=accept,
        apply_discount=discount,
        tourist_tax=make_per_night_tax(10.0),
    )

    p, n = percent(sample_bookings), per_night(sample_bookings)
    assert [b["id"] for b in p["bookings"]] == [b["id"] for b in n["bookings"]]
    for a, b in zip(p["bookings"], n["bookings"], strict=True):
        assert a["discount"] == pytest.approx(b["discount"])
        assert b["tourist_tax"] == pytest.approx(b["nights"] * 10.0)


def test_make_seasonal_discount_is_isolated_from_later_changes() -> None:
    """Тест: політика не залежить від змін зовнішнього словника."""
    rates = {"low": 0.5}
    policy = make_seasonal_discount("low", rates)
    rates["low"] = 0.99
    booking: Booking = {
        "id": 1,
        "room_type": "standard",
        "nights": 2,
        "price_per_night": 10.0,
        "status": "confirmed",
    }
    assert policy(booking, 20.0) == 10.0


def test_stamp_total_uses_injected_clock() -> None:
    """Тест: час приходить через інжектовану функцію."""
    fake_now = lambda: 1_700_000_000.0
    assert stamp_total(99.0, fake_now) == (99.0, 1_700_000_000.0)
    assert stamp_total(99.0, fake_now) == stamp_total(99.0, fake_now)


def test_stamp_report_does_not_mutate(sample_bookings: list[Booking]) -> None:
    """Тест: stamp_report не змінює звіт."""
    report = run_pure(sample_bookings)
    before = deepcopy(report)
    stamped = stamp_report(report, lambda: 1.0)
    assert report == before
    assert stamped["generated_at"] == 1.0
    assert "generated_at" not in report


def test_compose() -> None:
    """Тест: compose."""
    inc: Callable[[int], int] = lambda x: x + 1
    dbl: Callable[[int], int] = lambda x: x * 2
    assert compose(inc, dbl)(5) == 11
    assert compose(dbl, inc)(5) == 12


def test_pipe_builds_discount_from_small_functions() -> None:
    """Тест: знижка з маленьких функцій через pipe."""
    discount = pipe(make_percent_off(10), make_coupon(20.0))
    assert discount(200.0) == pytest.approx(160.0)
    assert make_coupon(500.0)(100.0) == 0.0

    booking: Booking = {
        "id": 1,
        "room_type": "standard",
        "nights": 1,
        "price_per_night": 200.0,
        "status": "confirmed",
    }
    assert lift_price_fn(discount)(booking, 200.0) == pytest.approx(160.0)


def test_make_multiplier() -> None:
    """Тест: фабрика множників."""
    triple = make_multiplier(3)
    assert triple(5) == 15
    assert [make_multiplier(k)(2) for k in (1, 2, 3)] == [2, 4, 6]


def test_mark_cancelled_returns_new_list(sample_bookings: list[Booking]) -> None:
    """Тест: mark_cancelled повертає новий список."""
    original = deepcopy(sample_bookings)
    updated = mark_cancelled(sample_bookings, [1, 2])
    assert sample_bookings == original
    assert updated is not sample_bookings
    assert [b["status"] for b in updated[:2]] == ["cancelled", "cancelled"]
    assert updated[2] is sample_bookings[2]


def test_totals_by_room_type(sample_bookings: list[Booking]) -> None:
    """Тест: суми за типами номерів."""
    result = run_pure(sample_bookings)
    totals = totals_by_room_type(result["bookings"])
    assert set(totals) == {"standard", "deluxe", "family"}
    assert sum(totals.values()) == pytest.approx(result["revenue"])
