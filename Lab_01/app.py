from core import (
    Booking,
    Report,
    lift_price_fn,
    make_coupon,
    make_min_nights_filter,
    make_per_night_tax,
    make_percent_off,
    make_processor,
    make_room_tax,
    make_seasonal_discount,
    pipe,
    process_bookings_pure,
    totals_by_room_type,
)


def render_report(title: str, report: Report) -> None:
    """Друкує звіт (I/O)."""
    print(f"=== {title} ===")
    print(
        f"{'ID':>4} {'Номер':<10} {'Ночей':>5} {'База':>10} {'Знижка':>9} "
        f"{'Збір':>9} {'Разом':>10}"
    )
    for b in report["bookings"]:
        print(
            f"{b['id']:>4} {b['room_type']:<10} {b['nights']:>5} "
            f"{b['base_price']:>10.2f} {b['discount']:>9.2f} "
            f"{b['tourist_tax']:>9.2f} {b['total']:>10.2f}"
        )
    print(f"Прийнято бронювань: {report['count']}")
    print(f"Дохід:              {report['revenue']:.2f}")
    for room_type, total in totals_by_room_type(report["bookings"]).items():
        print(f"  {room_type:<10} {total:>10.2f}")
    print()


def run() -> None:
    """Запускає обробку бронювань та виводить результати."""
    bookings: list[Booking] = [
        {
            "id": 1,
            "room_type": "standard",
            "nights": 3,
            "price_per_night": 1500.0,
            "status": "confirmed",
        },
        {
            "id": 2,
            "room_type": "deluxe",
            "nights": 5,
            "price_per_night": 2800.0,
            "status": "confirmed",
        },
        {
            "id": 3,
            "room_type": "suite",
            "nights": 1,
            "price_per_night": 5200.0,
            "status": "confirmed",
        },
        {
            "id": 4,
            "room_type": "suite",
            "nights": 7,
            "price_per_night": 4800.0,
            "status": "confirmed",
        },
        {
            "id": 5,
            "room_type": "standard",
            "nights": 4,
            "price_per_night": 1400.0,
            "status": "cancelled",
        },
        {
            "id": 6,
            "room_type": "deluxe",
            "nights": 10,
            "price_per_night": 2600.0,
            "status": "confirmed",
        },
        {
            "id": 7,
            "room_type": "standard",
            "nights": 2,
            "price_per_night": 1600.0,
            "status": "pending",
        },
        {
            "id": 8,
            "room_type": "family",
            "nights": 4,
            "price_per_night": 3200.0,
            "status": "confirmed",
        },
    ]
    season_discounts = {"low": 0.20, "mid": 0.10, "high": 0.0}
    tax_rates = {
        "standard": 0.01,
        "deluxe": 0.02,
        "suite": 0.03,
    }

    basic = process_bookings_pure(
        bookings,
        min_nights=2,
        season="low",
        season_discounts=season_discounts,
        tax_rates=tax_rates,
        default_tax_rate=0.015,
    )
    render_report("Завдання 1: process_bookings_pure", basic)

    standard = make_processor(
        accept=make_min_nights_filter(2),
        apply_discount=make_seasonal_discount("mid", season_discounts),
        tourist_tax=make_room_tax(tax_rates, default=0.015),
    )
    render_report("Завдання 2: make_processor (середній сезон)", standard(bookings))

    promo = make_processor(
        accept=make_min_nights_filter(1),
        apply_discount=lift_price_fn(pipe(make_percent_off(5), make_coupon(100.0))),
        tourist_tax=make_per_night_tax(30.0),
    )
    render_report("Завдання 2: make_processor (акційні політики)", promo(bookings))


if __name__ == "__main__":
    run()
