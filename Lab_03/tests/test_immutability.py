"""Тести незмінності моделі банківського рахунку (ЛР3, варіант 5)."""

from dataclasses import FrozenInstanceError, replace
from types import MappingProxyType

import pytest

from core import (
    account_interest,
    add_flag,
    add_transaction,
    block,
    freeze,
    index_by_id_and_flags,
    monthly_interest,
    remove_flag,
    unblock,
    update_balance,
    update_meta,
)
from model import Account, Transaction, make_meta


@pytest.fixture
def account() -> Account:
    """Базовий рахунок для тестів."""
    return Account(
        id=1,
        owner="Client",
        opening_balance=1000.0,
        balance=1200.0,
        transactions=(Transaction(1, "deposit", 200.0),),
        flags=frozenset({"salary"}),
        meta=make_meta(branch="Lviv"),
    )


def test_no_mutation_when_adding_transaction(account: Account) -> None:
    """Тест: додавання транзакції не змінює оригінал."""
    original = account
    snapshot = replace(account)
    new = add_transaction(account, "withdrawal", 300.0, "ATM")
    assert account is original
    assert account == snapshot
    assert new is not account
    assert len(new.transactions) == 2 and len(account.transactions) == 1
    assert new.balance == account.balance - 300.0
    assert new.transactions[-1] == Transaction(2, "withdrawal", 300.0, "ATM")


def test_update_balance_recalculates(account: Account) -> None:
    """Тест: баланс перераховується з транзакцій у новій копії."""
    broken = replace(account, balance=0.0)
    fixed = update_balance(broken)
    assert fixed.balance == 1200.0 and broken.balance == 0.0
    fee = add_transaction(account, "fee", 15.5)
    assert fee.balance == 1184.5


def test_transaction_validation(account: Account) -> None:
    """Тест: недодатна сума і нестача коштів дають помилку."""
    with pytest.raises(ValueError):
        add_transaction(account, "deposit", 0.0)
    with pytest.raises(ValueError):
        add_transaction(account, "withdrawal", 5000.0)
    overdraft = add_flag(account, "overdraft")
    assert add_transaction(overdraft, "withdrawal", 5000.0).balance == -3800.0


def test_block_and_unblock(account: Account) -> None:
    """Тест: блокування - pure update, заблокований рахунок не приймає операцій."""
    blocked = block(account)
    assert blocked.is_blocked() and not account.is_blocked()
    with pytest.raises(ValueError):
        add_transaction(blocked, "deposit", 10.0)
    assert unblock(blocked).flags == account.flags


def test_flags_pure_update(account: Account) -> None:
    """Тест: прапорці додаються і прибираються без мутації."""
    tagged = add_flag(account, "vip")
    assert tagged.flags == frozenset({"salary", "vip"})
    assert account.flags == frozenset({"salary"})
    assert remove_flag(tagged, "salary").flags == frozenset({"vip"})


def test_frozen_fields(account: Account) -> None:
    """Тест: поля frozen dataclass змінити не можна."""
    with pytest.raises(FrozenInstanceError):
        account.balance = 0.0  # type: ignore[misc]
    with pytest.raises(AttributeError):
        account.transactions.append(Transaction(2, "fee", 1.0))  # type: ignore[attr-defined]


def test_meta_is_read_only(account: Account) -> None:
    """Тест: meta - read-only MappingProxyType."""
    assert isinstance(account.meta, MappingProxyType)
    with pytest.raises(TypeError):
        account.meta["branch"] = "Kyiv"  # type: ignore[index]


def test_make_meta_copies_source() -> None:
    """Тест: make_meta копіює джерело, тож зміна dict не впливає на proxy."""
    source = {"branch": "Lviv"}
    meta = make_meta(**source)
    source["branch"] = "Kyiv"
    assert meta["branch"] == "Lviv"


def test_update_meta_returns_new_copy(account: Account) -> None:
    """Тест: update_meta повертає новий рахунок з новою мапою."""
    updated = update_meta(account, manager="Olena")
    assert dict(updated.meta) == {"branch": "Lviv", "manager": "Olena"}
    assert dict(account.meta) == {"branch": "Lviv"}


def test_hashability(account: Account) -> None:
    """Тест: Account і Transaction хешуються, працюють як ключі set/dict."""
    accounts = {account, add_flag(account, "vip")}
    assert len(accounts) == 2
    assert hash(Transaction(1, "deposit", 200.0)) == hash(account.transactions[0])
    index = index_by_id_and_flags(accounts)
    assert index[(1, frozenset({"salary"}))] == account


def test_mapping_proxy_is_not_hashable() -> None:
    """Тест: саме MappingProxyType заважає хешуванню, тому meta виключено з hash."""
    with pytest.raises(TypeError):
        hash(make_meta(a="b"))


def test_freeze_deep() -> None:
    """Тест: глибоке заморожування вкладених структур."""
    frozen = freeze({"flags": {"vip"}, "history": [1, [2, 3]], "info": {"k": "v"}})
    assert isinstance(frozen, MappingProxyType)
    assert frozen["flags"] == frozenset({"vip"})
    assert frozen["history"] == (1, (2, 3))
    assert isinstance(frozen["info"], MappingProxyType)


def test_interest_cached(account: Account) -> None:
    """Тест: відсотки рахуються правильно і кешуються lru_cache."""
    monthly_interest.cache_clear()
    assert account_interest(account) == 6.0
    assert account_interest(add_flag(account, "vip")) == 12.0
    account_interest(account)
    assert monthly_interest.cache_info().hits == 1
    assert monthly_interest(-10.0, False) == 0.0
