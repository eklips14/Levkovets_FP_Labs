# Лабораторна робота №6 (Варіант 5 - Обмеження частоти викликів)

## Опис
Замикання та декоратори як функції вищого порядку.

**Замикання (`closures.py`):**
- `make_counter(start)` - лічильник зі змінним станом через `nonlocal`;
- `make_logger(prefix, sink)` - логер, куди писати передається як залежність;
- `make_memory_sink()` - пара замикань для запису та читання історії (фейковий логер для тестів);
- `make_manual_clock(start)` - керований годинник (`clock`, `advance`) для моделювання часу без реального `sleep`;
- `sliding_window_limiter(max_calls, period, clock)` - лімітер ковзного вікна на основі `deque` міток часу;
- `fixed_window_limiter(max_calls, period, clock)` - лімітер фіксованого вікна з лічильником `used` у замиканні (`nonlocal`).

**Параметризовані декоратори (`decorators.py`):**
- `@rate_limit(max_calls, period, clock, strategy, logger)` - не більше `max_calls` викликів за `period` секунд, при перевищенні піднімає власний виняток `RateLimitExceeded` з полем `retry_after`;
- `@timed(label, unit, logger, clock)` - час виконання з ін'єктованими годинником і логером, лог пишеться навіть при винятку;
- `@count_calls(logger, counter_factory)` - лічильник викликів на основі замикання `make_counter`.

Усі декоратори використовують `functools.wraps`, а типи зберігаються через `ParamSpec` і `TypeVar`. Тести перевіряють `__name__`, `__doc__` і `__wrapped__`, межі часового вікна (виклик перед межею відхилено, рівно на межі - дозволено), працюють без реального часу і показують, як порядок композиції декораторів змінює поведінку.

## Структура проєкту
```text
Lab_06/
├── main.py
├── closures.py
├── decorators.py
├── README.md
├── requirements.txt
├── pyproject.toml
├── mypy.ini
├── .gitignore
├── tests/
│   ├── test_closures.py
│   └── test_decorators.py
└── report/
    └── Levkovets_Yuliia_FeP-22_V5.pdf
```

## Як запустити програму
```bash
pip install -r requirements.txt
python main.py
```

## Запуск тестів
```bash
python -m pytest -v
```

## Інструменти перевірки якості коду
```bash
mypy .
black --check .
ruff check .
```

## Автор
Левковець Юлія Сергіївна, група ФЕП-22с
