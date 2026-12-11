# Лабораторна робота №8 (Варіант 5 - Команди графічного редактора)

## Опис
Алгебраїчні типи даних «по-Python'івськи»: `Union`/`TypeAlias`, `Literal`, `Protocol`, структурний pattern matching `match/case`.

**Модель (`model.py`).** ADT як сума варіантів, кожен вузол - `@dataclass(frozen=True, slots=True)`:

```python
type Primitive = Move | Rotate | Scale | Delete
type Command = Primitive | Group
```

`Group` рекурсивний: містить `tuple` вкладених команд `Command` (макрос). Стан редактора `Scene` - незмінний `tuple` фігур `Shape` (`name`, `x`, `y`, `angle`, `scale`). Назву команди описано через `CommandName = Literal["move", "rotate", "scale", "delete"]`. Структурний контракт `SupportsCommands` (`Protocol`) дозволяє виконати будь-який об'єкт із методом `to_commands()`.

**Операції (`evaluator.py`).** Чисті функції з `match/case` без ланцюгів `if/elif`:
`kind`, `make_command` (побудова за `Literal`), `transform` (нова фігура після команди), `execute` (новий стан сцени), `run_script` (послідовність команд через `reduce`), `trace` (історія станів), `flatten`, `count_commands`, `depth`, `stats` (кількість команд кожного типу), `find`, `add_shape`. Команда над видаленою фігурою та нульовий або від'ємний масштаб спричиняють `EditorError`.

**Рендер (`pretty.py`).** `render` (однорядковий запис команди), `render_shape`, `pretty` (стан сцени), `tree` (структура сценарію з вкладеними групами).

Код проходить `mypy --strict` без помилок, вичерпність `match` контролює `assert_never`.

## Приклад
```text
script: group[3]
  [0]: move(logo, 10, -5)
  [1]: group[2]
    [0]: rotate(logo, 90°)
    [1]: scale(logo, x2)
  [2]: delete(frame)
```

## Структура проєкту
```text
Lab_08/
├── main.py
├── model.py
├── evaluator.py
├── pretty.py
├── README.md
├── requirements.txt
├── pyproject.toml
├── mypy.ini
├── tests/
│   └── test_editor.py
└── report/
    └── Levkovets_Yuliia_FeP-22_V5.pdf
```

## Як запустити програму
```bash
pip install -r requirements.txt
python main.py
```

## Запуск тестів і перевірки типів
```bash
python -m pytest -v
mypy --strict .
black --check .
ruff check .
```

## Автор
Левковець Юлія Сергіївна, група ФЕП-22с
