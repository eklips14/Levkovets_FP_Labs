# Лабораторна робота №2 (Варіант 5 - Спортивний рейтинг)

## Опис
Функції вищого порядку, lambda та композиція. Програма будує конвеєр перетворень над списком спортсменів без мутації вхідних даних.

Структура запису: `id`, `name`, `category`, `results`.

Конвеєр (`build_pipeline`, зібраний через `compose`):
1. нормалізувати імена (`map`);
2. обчислити кращий `best_result`, середній `avg_result` результат і бали `points` (`map`);
3. застосувати бонус для вибраної категорії (`map`);
4. відфільтрувати допущених спортсменів за мінімальною кількістю спроб (`filter` + `lambda`);
5. відсортувати за `points` спадно, при рівності за `id` (`sorted` з двома ключами);
6. взяти Top-N (`itertools.islice`).

Агрегація через `functools.reduce`: `count`, `sum_points`, `avg_points`.

- `core.py` - чисті трансформації, `compose`, `pipe`, `reduce_stats`.
- `app.py` - I/O та CLI (`argparse`), функція `run()`.
- `main.py` - точка входу програми.
- `tests/test_core.py` - тести Top-N, відсутності мутацій, агрегації та композиції.

## Структура проєкту
```text
Lab_02/
├── main.py
├── core.py
├── app.py
├── README.md
├── requirements.txt
├── tests/
│   └── test_core.py
└── report/
    └── Levkovets_Yuliia_FeP-22_V5.pdf
```

## Як запустити програму
```bash
pip install -r requirements.txt
python main.py
python app.py --top 2 --bonus-category senior --factor 1.2 --min-results 3
```

## Запуск тестів
```bash
python -m pytest -v
```

## Інструменти перевірки якості коду
```bash
mypy --strict core.py app.py main.py tests/test_core.py
black --check .
ruff check .
```

## Автор
Левковець Юлія Сергіївна, група ФЕП-22с
