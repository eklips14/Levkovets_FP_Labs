"""Точка входу лабораторної роботи №3, варіант 5."""

from core import account_interest, add_flag, add_transaction, block, update_meta
from model import Account, make_meta


def run() -> None:
    """Демонструє pure-оновлення незмінного банківського рахунку."""
    account = Account(
        id=501,
        owner="Левковець Ю.С.",
        opening_balance=1000.0,
        balance=1000.0,
        meta=make_meta(branch="Lviv", currency="UAH"),
    )
    step1 = add_transaction(account, "deposit", 2500.0, "Зарплата")
    step2 = add_transaction(step1, "withdrawal", 800.0, "Оренда")
    step3 = add_transaction(step2, "fee", 15.0, "Обслуговування")
    step4 = add_flag(step3, "vip")
    step5 = block(update_meta(step4, manager="Olena"))

    for name, a in [("початковий", account), ("після оновлень", step5)]:
        print(f"--- {name} ---")
        print(f"баланс: {a.balance} грн, прапорці: {sorted(a.flags)}")
        print(f"транзакції: {[(t.kind, t.amount) for t in a.transactions]}")
        print(f"meta: {dict(a.meta)}, відсотки/міс: {account_interest(a)} грн")
    try:
        add_transaction(step5, "deposit", 100.0)
    except ValueError as err:
        print(f"\nспроба операції із заблокованим рахунком: {err}")
    print(f"оригінал не змінився: {account.transactions == () and not account.flags}")
    print(f"нова копія: {step5 is not account}, hash: {hash(step5) != hash(account)}")


def main() -> None:
    """Запуск демонстрації незмінної моделі рахунку."""
    run()


if __name__ == "__main__":
    main()
