# Лабораторна робота №5 (Варіант 5 - Рухоме середнє температур)

## Опис
Ліниві обчислення: генератори та `itertools`.

**Варіант 5 (`temperatures.py`).** Потік температурних вимірювань (скінченний або нескінченний симульований). Значення обчислюються лише в міру запиту, нескінченні потоки завжди обмежуються `take`/`islice`/`takewhile` або параметром `limit`.

- `simulated_temperatures(base, amplitude, period)` - нескінченний детермінований потік температур (власний генератор з `yield`);
- `numbered(temps)` - нумерація вимірювань (`count` + `starmap`);
- `smoothed(temps, k)` - рухоме середнє по вікнах `k` (`map` над `sliding_window`);
- `temperature_deltas(temps)` - зміни між сусідніми вимірюваннями (`starmap`);
- `averages_by_window(temps, ks, n)` - середні для кількох вікон з одного потоку (`tee`);
- `first_above(temps, threshold)` / `first_n_above(...)` - перші значення, що перевищують поріг (`dropwhile`);
- `first_average_above(temps, k, threshold)` - перше вікно із середнім вище порогу;
- `warm_spell(temps, threshold)` - перший безперервний відрізок вище порогу (`dropwhile` + `takewhile`);
- `until_threshold(temps, threshold)` - значення до першого перевищення (`takewhile`).

**Базова частина (`streams.py`).** `fib_stream`, `naturals`, `take`, `drop`, `sliding_window` (через `deque(maxlen=k)`), `moving_average`, `chunked`, обгортки над `accumulate`, `takewhile`, `dropwhile`.

Тести перевіряють лінивість: з джерела береться рівно стільки елементів, скільки запитано. Також перевірено крайні випадки: порожнє джерело, `n=0`, `k` більше за довжину потоку, некоректний розмір вікна.

## Структура проєкту
```text
Lab_05/
├── main.py
├── temperatures.py
├── streams.py
├── README.md
├── requirements.txt
├── pyproject.toml
├── mypy.ini
├── .gitignore
├── tests/
│   ├── test_temperatures.py
│   ├── test_fib_stream.py
│   ├── test_take_drop.py
│   ├── test_sliding_window.py
│   └── test_accumulate.py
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
