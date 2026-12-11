"""Pure-оновлення та бізнес-функції банківського рахунку (ЛР3, варіант 5)."""

from collections.abc import Iterable, Mapping
from dataclasses import replace
from functools import lru_cache
from types import MappingProxyType

from model import BLOCKED, Account, Kind, Transaction, make_meta

OVERDRAFT = "overdraft"


def update_balance(account: Account) -> Account:
    """Pure update: перераховує баланс з початкового залишку і транзакцій."""
    total = account.opening_balance + sum(
        tx.signed_amount() for tx in account.transactions
    )
    return account.with_balance(round(total, 2))


def add_transaction(
    account: Account, kind: Kind, amount: float, description: str = ""
) -> Account:
    """Pure update: додає транзакцію (конкатенація tuple) і оновлює баланс."""
    if amount <= 0:
        raise ValueError("Сума транзакції має бути додатною")
    if account.is_blocked():
        raise ValueError(f"Рахунок {account.id} заблоковано")
    tx = Transaction(len(account.transactions) + 1, kind, amount, description)
    if tx.signed_amount() + account.balance < 0 and OVERDRAFT not in account.flags:
        raise ValueError("Недостатньо коштів на рахунку")
    return update_balance(account.with_transaction(tx))


def add_flag(account: Account, flag: str) -> Account:
    """Pure update: додає прапорець (операція frozenset)."""
    return account.with_flag(flag)


def remove_flag(account: Account, flag: str) -> Account:
    """Pure update: прибирає прапорець (різниця frozenset)."""
    return replace(account, flags=account.flags - frozenset({flag}))


def block(account: Account) -> Account:
    """Pure update: блокує рахунок."""
    return add_flag(account, BLOCKED)


def unblock(account: Account) -> Account:
    """Pure update: розблоковує рахунок."""
    return remove_flag(account, BLOCKED)


def update_meta(account: Account, **changes: str) -> Account:
    """Pure update: нова read-only мапа метаданих клієнта з доданими значеннями."""
    return replace(account, meta=make_meta(**{**account.meta, **changes}))


@lru_cache(maxsize=None)
def monthly_interest(balance: float, vip: bool) -> float:
    """Місячні відсотки на залишок: 6% річних / 12, для VIP - 12% річних."""
    if balance <= 0:
        return 0.0
    rate = 0.12 if vip else 0.06
    return round(balance * rate / 12, 2)


def account_interest(account: Account) -> float:
    """Відсотки для конкретного рахунку (кешований розрахунок)."""
    return monthly_interest(account.balance, "vip" in account.flags)


def freeze(obj: object) -> object:
    """Глибоке заморожування: dict -> proxy, list -> tuple, set -> frozenset."""
    if isinstance(obj, Mapping):
        return MappingProxyType({k: freeze(v) for k, v in obj.items()})
    if isinstance(obj, (set, frozenset)):
        return frozenset(freeze(x) for x in obj)
    if isinstance(obj, (list, tuple)):
        return tuple(freeze(x) for x in obj)
    return obj


def index_by_id_and_flags(
    accounts: Iterable[Account],
) -> Mapping[tuple[int, frozenset[str]], Account]:
    """Індекс рахунків за ключем (id, flags) - працює завдяки хешованості."""
    return MappingProxyType({(a.id, a.flags): a for a in accounts})
