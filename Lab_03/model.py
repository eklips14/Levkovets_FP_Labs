"""Незмінна модель банківського рахунку (ЛР3, варіант 5)."""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import Literal

Kind = Literal["deposit", "withdrawal", "fee"]

BLOCKED = "blocked"


def make_meta(**kwargs: str) -> Mapping[str, str]:
    """Створює read-only мапу метаданих клієнта з копії переданих значень."""
    return MappingProxyType(dict(kwargs))


@dataclass(frozen=True, slots=True)
class Transaction:
    """Банківська транзакція."""

    id: int
    kind: Kind
    amount: float
    description: str = ""

    def signed_amount(self) -> float:
        """Сума зі знаком: надходження додатне, списання від'ємне."""
        return self.amount if self.kind == "deposit" else -self.amount


@dataclass(frozen=True, slots=True)
class Account:
    """Рахунок. Транзакції - tuple, прапорці - frozenset, meta - MappingProxyType.

    Поле meta виключено з хешу (hash=False), бо MappingProxyType не хешується.
    """

    id: int
    owner: str
    opening_balance: float = 0.0
    balance: float = 0.0
    transactions: tuple[Transaction, ...] = ()
    flags: frozenset[str] = frozenset()
    meta: Mapping[str, str] = field(default_factory=make_meta, hash=False)

    def is_blocked(self) -> bool:
        """Чи заблоковано рахунок."""
        return BLOCKED in self.flags

    def with_transaction(self, tx: Transaction) -> "Account":
        """Повертає новий рахунок з доданою транзакцією."""
        return replace(self, transactions=self.transactions + (tx,))

    def with_flag(self, flag: str) -> "Account":
        """Повертає новий рахунок з доданим прапорцем."""
        return replace(self, flags=self.flags | frozenset({flag}))

    def with_balance(self, balance: float) -> "Account":
        """Повертає новий рахунок з новим балансом."""
        return replace(self, balance=balance)
