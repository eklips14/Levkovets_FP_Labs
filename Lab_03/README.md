# Лабораторна робота №3 (Варіант 5 - Банківський рахунок)

## Опис
Незмінні структури даних (immutability). Мутабельну модель банківського рахунку перетворено на незмінну:

- `Transaction` і `Account` - `@dataclass(frozen=True, slots=True)`;
- транзакції `transactions` - `tuple[Transaction, ...]` замість `list`;
- прапорці `flags` - `frozenset[str]` замість `set` (`blocked`, `vip`, `overdraft`, ...);
- метадані клієнта `meta` - `MappingProxyType` (read-only) з копією джерела (`make_meta`);
- тип транзакції обмежено `Literal["deposit", "withdrawal", "fee"]`.

Pure-оновлення (`core.py`) повертають нові об'єкти через `dataclasses.replace`, конкатенацію tuple та операції frozenset:
`add_transaction` (з перевіркою суми, блокування і залишку), `update_balance` (перерахунок балансу з транзакцій), `block`, `unblock`, `add_flag`, `remove_flag`, `update_meta`.

Просунуті завдання: `freeze(obj)` для глибокого заморожування, кешування нарахування відсотків через `functools.lru_cache`, індекс рахунків за ключем `(id, flags)`.

**Хешованість.** `Transaction` і `Account` хешуються. `MappingProxyType` не хешується, тому поле `meta` виключено з хешу (`field(hash=False)`). Це перевірено тестами.

## Структура проєкту
```text
Lab_03/
├── main.py
├── model.py
├── core.py
├── README.md
├── requirements.txt
├── pyproject.toml
├── mypy.ini
├── tests/
│   ├── test_immutability.py
│   └── test_performance.py
└── report/
    └── Levkovets_Yuliia_FeP-22_V5.pdf
```

## Як запустити програму
```bash
pip install -r requirements.txt
python main.py
```

## Запуск тестів і вимірювання часу
```bash
python -m pytest -v
python -m pytest --durations=5
```

Результат `pytest --durations=0 --durations-min=0 tests/test_performance.py`:

| Тест | Операцій | Час |
|---|---|---|
| до: транзакції, `list.append` + `+=` балансу | 2 000 | 0.00 s |
| після: транзакції, нова копія `tuple` + перерахунок балансу | 2 000 | 0.20 s |
| до: прапорці, `set.add` | 20 000 | 0.01 s |
| після: прапорці, нова копія `frozenset` + `replace` | 20 000 | 0.09 s |

## Інструменти перевірки якості коду
```bash
mypy .
black --check .
ruff check .
```

## Висновок
Незмінні структури дають референтну прозорість, хешованість (рахунки можна класти в `set` і використовувати як ключі `dict`) та захист від випадкових змін: спроба змінити баланс, список транзакцій чи `meta` викликає виняток, а історія операцій завжди узгоджена з балансом. Накладні витрати - створення нової копії при кожному оновленні: на 20 000 оновлень прапорців це десятки мілісекунд, а накопичення транзакцій через конкатенацію tuple з перерахунком балансу має квадратичну складність. Для навчальних і більшості прикладних обсягів ця ціна несуттєва.

## Автор
Левковець Юлія Сергіївна, група ФЕП-22с
