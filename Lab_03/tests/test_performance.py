"""Порівняння часу: мутабельна версія (до) і незмінна (після).

Запуск: python -m pytest --durations=5
"""

from typing import Any

from core import add_flag, add_transaction
from model import Account

TX_STEPS = 2_000
FLAG_UPDATES = 20_000


def add_tx_mutable(account: dict[str, Any], amount: float) -> None:
    """Мутабельна версія «до»: дописує транзакцію і змінює баланс на місці."""
    account["transactions"].append({"kind": "deposit", "amount": amount})
    account["balance"] += amount


def add_flag_mutable(account: dict[str, Any], flag: str) -> None:
    """Мутабельна версія «до»: додає прапорець на місці."""
    account["flags"].add(flag)


def test_before_transactions_mutable() -> None:
    """До: TX_STEPS in-place додавань транзакцій."""
    account: dict[str, Any] = {"id": 1, "balance": 0.0, "transactions": []}
    for _ in range(TX_STEPS):
        add_tx_mutable(account, 1.0)
    assert len(account["transactions"]) == TX_STEPS


def test_after_transactions_immutable() -> None:
    """Після: TX_STEPS pure-оновлень, кожне створює новий tuple транзакцій."""
    account = Account(id=1, owner="Client")
    for _ in range(TX_STEPS):
        account = add_transaction(account, "deposit", 1.0)
    assert len(account.transactions) == TX_STEPS


def test_before_flags_mutable() -> None:
    """До: FLAG_UPDATES in-place додавань прапорців."""
    account: dict[str, Any] = {"id": 1, "flags": set()}
    for i in range(FLAG_UPDATES):
        add_flag_mutable(account, f"F{i % 10}")
    assert len(account["flags"]) == 10


def test_after_flags_immutable() -> None:
    """Після: FLAG_UPDATES pure-оновлень прапорців через frozenset."""
    account = Account(id=1, owner="Client")
    for i in range(FLAG_UPDATES):
        account = add_flag(account, f"F{i % 10}")
    assert len(account.flags) == 10
