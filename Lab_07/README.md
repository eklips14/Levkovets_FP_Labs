# Лабораторна робота №7 (Варіант 5 - Результати спортивних змагань)

## Опис
`functools` та `operator`: `partial`, `reduce`, `singledispatch`, `total_ordering`, `itemgetter`, `attrgetter`, `methodcaller`.

Вхідні дані: спортсмени з полями `name`, `country`, `points`, `penalties`, `age`.

**Конвеєр (`core.py`).** `pipeline(value, *funcs)` реалізовано через `functools.reduce`. Функція `clean_and_rank(src, top, min_age, max_penalties, country)`:
1. завантажує дані через `load_results`;
2. нормалізує записи (`itemgetter` + `methodcaller("strip")`, `methodcaller("title")`, `methodcaller("upper")`, приведення типів) і обчислює `final_points = points - penalties`;
3. відбирає допущених спортсменів за віком і лімітом штрафів (`filter` + `partial(age_at_least, ...)`, `partial(penalties_at_most, ...)`), опційно за країною;
4. сортує за `final_points` спадно, `penalties` зростанням, `name` зростанням (стабільне сортування з `itemgetter`);
5. повертає Top-N.

Додатково: `total_points` через `reduce(add, ...)`, командний залік `team_totals` через `reduce` (сума `final_points` за країнами), `best_by_country` через `reduce` і порівняння `Athlete`, `names` через `attrgetter`.

**Поліморфний API (`loaders.py`).** `load_results` на `@singledispatch` приймає JSON-рядок, шлях `str` або `pathlib.Path` до `.json`/`.csv`, відкритий текстовий файл (JSON або CSV) і готовий список словників.

**Порівняння (`models.py`).** Клас `Athlete` з `@total_ordering`: реалізовано `__eq__` і `__lt__` за ключем (`final_points`, менші `penalties`, `name`), для чужих типів повертається `NotImplemented`.

## Структура проєкту
```text
Lab_07/
├── main.py
├── core.py
├── loaders.py
├── models.py
├── sample_data.json
├── sample_data.csv
├── README.md
├── requirements.txt
├── pyproject.toml
├── mypy.ini
├── tests/
│   └── test_lab07.py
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
