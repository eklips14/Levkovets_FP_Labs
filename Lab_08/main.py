"""Точка входу лабораторної роботи №8, варіант 5."""

from dataclasses import dataclass

from evaluator import EditorError, count_commands, depth, execute, run_script, stats
from model import Command, Delete, Group, Move, Rotate, Scale, Scene, Shape
from pretty import pretty, render, tree


@dataclass(frozen=True)
class Spin:
    """Довільний макрос, що підходить під протокол SupportsCommands."""

    target: str
    steps: int

    def to_commands(self) -> tuple[Command, ...]:
        """Повний оберт фігури за steps однакових поворотів."""
        return tuple(Rotate(self.target, 360 / self.steps) for _ in range(self.steps))


def run() -> None:
    """Демонструє ADT, match/case та виконання сценарію команд."""
    scene = Scene((Shape("logo"), Shape("banner", x=50, y=20), Shape("frame")))
    script = Group(
        (
            Move("logo", 10, -5),
            Rotate("logo", 90),
            Group((Scale("banner", 2), Move("banner", -10, 0), Rotate("banner", 450))),
            Delete("frame"),
        )
    )
    print("Початковий стан:\n" + pretty(scene))
    print("\nСценарій:\n" + tree(script))
    print("\nКомпактно:", render(script))
    print(f"Вузлів: {count_commands(script)}, глибина: {depth(script)}")
    print(f"Статистика за типами: {stats([script])}")

    result = run_script(scene, [script, Spin("logo", 4)])
    print("\nПісля виконання:\n" + pretty(result))
    print(f"Початковий стан не змінився: {len(scene.shapes)} фігури")

    for bad in (Move("frame", 1, 1), Scale("logo", 0)):
        try:
            execute(result, bad)
        except EditorError as error:
            print(f"Помилка {render(bad)}: {error}")


def main() -> None:
    """Запуск демонстрації графічного редактора."""
    run()


if __name__ == "__main__":
    main()
