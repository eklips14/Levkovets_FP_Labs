"""Точка входу лабораторної роботи №6, варіант 5."""

from closures import make_logger, make_manual_clock
from decorators import RateLimitExceeded, count_calls, rate_limit, timed

clock, advance = make_manual_clock()
log = make_logger("API", print)


@timed("send", unit="ms", logger=log, clock=clock)
@rate_limit(3, 10.0, clock=clock, logger=log)
@count_calls(logger=log)
def send_message(user: str, text: str) -> str:
    """Імітує надсилання повідомлення (0.2 с модельного часу)."""
    advance(0.2)
    return f"надіслано {user}: {text}"


@rate_limit(2, 5.0, clock=clock, strategy="fixed")
def fetch_weather(city: str) -> str:
    """Повертає прогноз погоди для міста."""
    return f"{city}: +21°C"


def call_send(user: str, text: str) -> None:
    """Викликає send_message і друкує результат або відмову."""
    try:
        print(f"  t={clock():5.2f} -> {send_message(user, text)}")
    except RateLimitExceeded as error:
        print(f"  t={clock():5.2f} -> відмова: {error}")


def run() -> None:
    """Демонструє обмеження частоти, таймінг і лічильник викликів."""
    print("Ковзне вікно: 3 виклики за 10 с")
    for i in range(1, 5):
        call_send("olena", f"повідомлення {i}")
    advance(9.4)
    call_send("petro", "після межі вікна")

    print("\nФіксоване вікно: 2 виклики за 5 с")
    for city in ("Київ", "Львів", "Одеса"):
        try:
            print(f"  t={clock():5.2f} -> {fetch_weather(city)}")
        except RateLimitExceeded as error:
            print(f"  t={clock():5.2f} -> відмова: {error}")
    print(f"Метадані збережено: {send_message.__name__}")
    print(f"Докстрінг: {send_message.__doc__}")


def main() -> None:
    """Запуск демонстрації декораторів."""
    run()


if __name__ == "__main__":
    main()
