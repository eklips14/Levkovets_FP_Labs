from collections.abc import Iterable, Mapping, Sequence
from typing import Callable, TypedDict  # noqa: UP035


class Booking(TypedDict, total=False):
    """Запис про бронювання готельного номера."""

    id: int
    room_type: str
    nights: int
    price_per_night: float
    status: str
    base_price: float
    discount: float
    tourist_tax: float
    total: float


class Report(TypedDict):
    """Результат обробки: кількість, дохід і нові записи."""

    count: int
    revenue: float
    bookings: list[Booking]


PriceFn = Callable[[float], float]
DiscountFn = Callable[[Booking, float], float]
TaxFn = Callable[[Booking, float], float]
AcceptFn = Callable[[Booking], bool]
NowFn = Callable[[], float]
Processor = Callable[[Iterable[Booking]], Report]


def base_price(booking: Booking) -> float:
    """Базова ціна: кількість ночей помножена на ціну за ніч."""
    return booking["nights"] * booking["price_per_night"]


def is_confirmed(booking: Booking) -> bool:
    """Перевіряє, чи бронювання підтверджено."""
    return booking["status"] == "confirmed"


def seasonal_discount_rate(season: str, rates: Mapping[str, float]) -> float:
    """Ставка сезонної знижки для вибраного сезону."""
    return rates.get(season, 0.0)


def tourist_tax_rate_for(
    room_type: str, rates: Mapping[str, float], default: float
) -> float:
    """Ставка туристичного збору для типу номера."""
    return rates.get(room_type, default)


def with_pricing(
    booking: Booking, *, base: float, discount: float, tourist_tax: float
) -> Booking:
    """Створює новий запис з цінами (без мутації вхідного словника)."""
    return {
        **booking,
        "base_price": base,
        "discount": discount,
        "tourist_tax": tourist_tax,
        "total": base - discount + tourist_tax,
    }


def summarize(bookings: Sequence[Booking]) -> Report:
    """Формує звіт з оброблених записів."""
    return {
        "count": len(bookings),
        "revenue": sum(b["total"] for b in bookings),
        "bookings": list(bookings),
    }


def process_bookings_pure(
    bookings: Iterable[Booking],
    *,
    min_nights: int,
    season: str,
    season_discounts: Mapping[str, float],
    tax_rates: Mapping[str, float],
    default_tax_rate: float,
) -> Report:
    """Чиста обробка бронювань з явно переданими параметрами."""
    confirmed = (b for b in bookings if is_confirmed(b))
    qualified = (b for b in confirmed if b["nights"] >= min_nights)
    rate = seasonal_discount_rate(season, season_discounts)

    priced: list[Booking] = []
    for b in qualified:
        base = base_price(b)
        discount = base * rate
        discounted = base - discount
        tax = discounted * tourist_tax_rate_for(
            b["room_type"], tax_rates, default_tax_rate
        )
        priced.append(with_pricing(b, base=base, discount=discount, tourist_tax=tax))

    return summarize(priced)


def make_processor(
    *,
    accept: AcceptFn,
    apply_discount: DiscountFn,
    tourist_tax: TaxFn,
) -> Processor:
    """Фабрика, яка створює обробник з Callable-політиками."""

    def price_one(booking: Booking) -> Booking:
        """Обчислює вартість одного бронювання."""
        base = base_price(booking)
        discounted = apply_discount(booking, base)
        tax = tourist_tax(booking, discounted)
        return with_pricing(
            booking, base=base, discount=base - discounted, tourist_tax=tax
        )

    def process(bookings: Iterable[Booking]) -> Report:
        """Обробляє список бронювань."""
        priced = [price_one(b) for b in bookings if accept(b)]
        return summarize(priced)

    return process


def make_min_nights_filter(min_nights: int) -> AcceptFn:
    """Політика фільтра: підтверджені бронювання від min_nights ночей."""
    return lambda b: is_confirmed(b) and b["nights"] >= min_nights


def make_seasonal_discount(season: str, rates: Mapping[str, float]) -> DiscountFn:
    """Політика сезонної знижки."""
    rate = seasonal_discount_rate(season, dict(rates))
    return lambda _b, price: price * (1 - rate)


def make_room_tax(rates: Mapping[str, float], default: float = 0.0) -> TaxFn:
    """Політика туристичного збору у відсотках за типом номера."""
    frozen = dict(rates)
    return lambda b, price: price * tourist_tax_rate_for(
        b["room_type"], frozen, default
    )


def make_per_night_tax(fee_per_night: float) -> TaxFn:
    """Політика туристичного збору: фіксована сума за ніч."""
    return lambda b, _price: b["nights"] * fee_per_night


def lift_price_fn(fn: PriceFn) -> DiscountFn:
    """Перетворює функцію ціни на політику знижки."""
    return lambda _b, price: fn(price)


def stamp_total(total: float, now: NowFn) -> tuple[float, float]:
    """Повертає суму і час, отриманий через інжектовану функцію."""
    return total, now()


def stamp_report(report: Report, now: NowFn) -> dict[str, object]:
    """Повертає новий звіт з позначкою часу."""
    return {**report, "generated_at": now()}


def compose[A, B, C](f: Callable[[B], C], g: Callable[[A], B]) -> Callable[[A], C]:
    """Композиція функцій: compose(f, g)(x) == f(g(x))."""
    return lambda x: f(g(x))


def pipe(*fns: PriceFn) -> PriceFn:
    """Послідовно застосовує функції зліва направо."""

    def identity(x: float) -> float:
        """Повертає аргумент без змін."""
        return x

    result: PriceFn = identity
    for fn in fns:
        result = compose(fn, result)
    return result


def make_multiplier(k: int) -> Callable[[int], int]:
    """Фабрика множників."""
    return lambda x: x * k


def make_percent_off(percent: float) -> PriceFn:
    """Знижка у відсотках."""
    return lambda price: price * (1 - percent / 100)


def make_coupon(amount: float) -> PriceFn:
    """Купон на фіксовану суму."""
    return lambda price: max(0.0, price - amount)


def mark_cancelled(bookings: Sequence[Booking], ids: Iterable[int]) -> list[Booking]:
    """Повертає новий список зі скасованими бронюваннями."""
    to_cancel = frozenset(ids)
    return [
        {**b, "status": "cancelled"} if b["id"] in to_cancel else b for b in bookings
    ]


def totals_by_room_type(bookings: Sequence[Booking]) -> dict[str, float]:
    """Сума total за типами номерів."""
    room_types = sorted({b["room_type"] for b in bookings})
    return {
        room: sum(b["total"] for b in bookings if b["room_type"] == room)
        for room in room_types
    }
